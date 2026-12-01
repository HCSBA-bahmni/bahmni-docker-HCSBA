import argparse
import json
import os
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import build_opener, HTTPRedirectHandler, ProxyHandler, Request


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def main():
    parser = argparse.ArgumentParser(description='Comprueba la instancia Odoo 20 en loopback')
    parser.add_argument('--env-file', type=Path, default=Path(__file__).resolve().parent / '.env')
    parser.add_argument('--port', type=int, help='Puerto local si se usa un túnel SSH')
    args = parser.parse_args()
    settings = {}
    for line in args.env_file.read_text(encoding='utf-8-sig').splitlines():
        key, separator, value = line.partition('=')
        if separator and not key.lstrip().startswith('#'):
            settings[key.strip()] = value.strip()
    port = args.port or int(settings.get('ODOO20_PORT', '18069'))
    origin = f'http://127.0.0.1:{port}'
    web = build_opener(ProxyHandler({}), NoRedirect())
    with web.open(origin + '/web/login', timeout=15) as login:
        if login.status != 200 or b'name="login"' not in login.read():
            raise RuntimeError('El formulario de Odoo no está disponible')
    try:
        with web.open(origin + '/web/database/manager', timeout=15):
            raise RuntimeError('El gestor de bases de datos está disponible')
    except HTTPError as error:
        if error.code != 403:
            raise

    password = os.environ.get('ODOO20_ADMIN_PASSWORD') or settings['ODOO20_ADMIN_PASSWORD']
    payload = {'jsonrpc': '2.0', 'params': {'db': 'odoo', 'login': 'admin', 'password': password}}
    request = Request(origin + '/web/session/authenticate', data=json.dumps(payload).encode(),
                      headers={'Content-Type': 'application/json'})
    with web.open(request, timeout=20) as response:
        session = json.load(response).get('result') or {}
    version = session.get('server_version', '')
    if not session.get('uid') or not version.startswith('20.0'):
        raise RuntimeError('Odoo 20 no autenticó la cuenta de administración')
    print(json.dumps({'version': version, 'formulario': 200, 'gestorBase': 403, 'sesion': True}))


if __name__ == '__main__':
    main()
