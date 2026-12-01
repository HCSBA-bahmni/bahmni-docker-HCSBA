import argparse
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.error import URLError
from urllib.request import HTTPSHandler, ProxyHandler, Request, build_opener
import ssl


LEGACY_APP = 'bahmni-standard-odoo-1'
LEGACY_DB = 'bahmni-standard-odoodb-1'
APACHE = 'bahmni-standard-proxy-1'
APACHE_CONF = '/usr/local/apache2/conf/bahmni-proxy.conf'
OLD_UPSTREAM = 'http://odoo:8069$1'
NEW_UPSTREAM = 'http://hcsba-odoo20-erp:8081$1'
TARGET = '10.68.174.225'


def execute(*args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)


def replace_file(path, content):
    # Retain the inode of Apache's running bind mount.
    with path.open('w', encoding='utf-8', newline='\n') as file:
        file.write(content)
        file.flush()
        os.fsync(file.fileno())


def check_apache():
    args = subprocess.check_output(['docker', 'exec', APACHE, 'cat', '/proc/1/cmdline']).decode().split('\0')
    if not args[0].endswith('httpd'):
        raise RuntimeError('El proceso principal del proxy no es Apache')
    defines = []
    options = iter(args[1:])
    for option in options:
        if option == '-D':
            defines.extend((option, next(options)))
        elif option.startswith('-D'):
            defines.append(option)
    execute('docker', 'exec', APACHE, 'httpd', '-t', *defines)


def reload_apache():
    check_apache()
    execute('docker', 'kill', '--signal', 'USR1', APACHE)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('prepare', 'apply', 'rollback'))
    parser.add_argument('--bahmni', type=Path, required=True)
    parser.add_argument('--backup', type=Path, required=True)
    parser.add_argument('--ca', type=Path, required=True)
    args = parser.parse_args()
    if os.geteuid() != 0:
        raise RuntimeError('Ejecute esta operación con privilegios de Docker y acceso al respaldo')
    args.backup.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.umask(0o077)
    root = Path(__file__).resolve().parent
    apache = args.bahmni / 'production-225/bahmni-proxy.conf'
    legacy_compose = args.bahmni / 'docker-compose.yml'
    original_proxy = args.backup / 'bahmni-proxy.before.conf'
    original_compose = args.backup / 'legacy-compose.before.yml'
    base = ('docker', 'compose', '-p', 'hcsba-odoo20', '-f', 'compose.yml', '--env-file', '.env')
    target = (*base, '-f', 'compose.erp225.yml', '--env-file', '.env.erp225')

    def rollback():
        connector = subprocess.check_output(['docker', 'ps', '-q', '--filter',
                                             'label=com.docker.compose.project=hcsba-odoo20',
                                             '--filter', 'label=com.docker.compose.service=connector'], text=True).strip()
        if connector:
            execute('docker', 'stop', *connector.splitlines())
        execute(*base, 'up', '-d', '--no-deps', 'proxy', cwd=root)
        replace_file(apache, original_proxy.read_text())
        replace_file(legacy_compose, original_compose.read_text())
        execute('docker', 'update', '--restart', 'unless-stopped', LEGACY_DB, LEGACY_APP)
        execute('docker', 'start', LEGACY_DB, LEGACY_APP)
        reload_apache()

    if args.action == 'rollback':
        rollback()
        return

    existing = apache.read_text()
    if existing.count(OLD_UPSTREAM) != 1:
        raise ValueError('El proxy activo no contiene una única ruta ERP original')
    mounted = subprocess.check_output(['docker', 'inspect', APACHE, '--format', '{{range .Mounts}}{{if eq .Destination "'
                                       + APACHE_CONF + '"}}{{.Source}}{{end}}{{end}}'], text=True).strip()
    if Path(mounted).resolve() != apache.resolve():
        raise ValueError('El proxy activo monta otro archivo')
    for saved, text in ((original_proxy, existing), (original_compose, legacy_compose.read_text())):
        if saved.exists() and saved.read_text() != text:
            raise ValueError(f'El archivo cambió desde el respaldo {saved.name}')
        if not saved.exists():
            saved.write_text(text, encoding='utf-8')
    tls = args.bahmni / 'production-225/tls'
    environment = f'ODOO20_ERP_BIND_IP={TARGET}\nODOO20_ERP_TLS_CERT={tls / "cert.pem"}\nODOO20_ERP_TLS_KEY={tls / "key.pem"}\n'
    (root / '.env.erp225').write_text(environment, encoding='utf-8')
    execute(*target, 'config', '--quiet', cwd=root)
    execute(*target, 'run', '--rm', '--no-deps', 'proxy', 'nginx', '-t', cwd=root)
    check_apache()
    if args.action == 'prepare':
        return

    disabled = original_compose.read_text()
    for service in ('odoo', 'odoodb', 'odoo-connect'):
        pattern = rf'(?m)^(  {re.escape(service)}:\n    profiles:)[^\n]+$'
        disabled, count = re.subn(pattern, r'\1 ["odoo16-rollback"]', disabled)
        if not count and service == 'odoo-connect' and not re.search(r'(?m)^  odoo-connect:', disabled):
            continue
        if count != 1:
            raise ValueError(f'No se encontró el perfil anterior de {service}')

    opener = build_opener(ProxyHandler({}), HTTPSHandler(context=ssl.create_default_context(cafile=str(args.ca))))

    def verify_login(request):
        for attempt in range(8):
            try:
                with opener.open(request, timeout=8) as page:
                    if page.status == 200 and b'name="login"' in page.read():
                        return
            except (URLError, TimeoutError):
                if attempt == 7:
                    raise
            time.sleep(1)
        raise RuntimeError('La ruta ERP no devolvió el formulario de Odoo')

    try:
        execute('docker', 'stop', LEGACY_APP, LEGACY_DB)
        execute(*target, 'up', '-d', '--no-deps', '--wait', '--wait-timeout', '60', 'proxy', cwd=root)
        verify_login(f'https://{TARGET}:8069/web/login')
        replace_file(apache, existing.replace(OLD_UPSTREAM, NEW_UPSTREAM))
        reload_apache()
        verify_login(Request(f'https://{TARGET}/web/login', headers={'Host': 'erp-hpd'}))
        with opener.open(f'https://{TARGET}/bahmni/api/health', timeout=15) as next_health:
            if next_health.status != 200:
                raise RuntimeError('La comprobación de salud de Next.js falló')
        replace_file(legacy_compose, disabled)
        execute('docker', 'update', '--restart', 'no', LEGACY_APP, LEGACY_DB)
    except BaseException:
        rollback()
        raise


if __name__ == '__main__':
    main()
