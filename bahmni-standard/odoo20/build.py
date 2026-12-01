import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


def run(*args, cwd):
    subprocess.run(args, cwd=cwd, check=True)


def main():
    root = Path(__file__).resolve().parent
    sources = json.loads((root / 'sources.json').read_text(encoding='utf-8'))
    with TemporaryDirectory(prefix='hcsba-odoo20-') as checkout:
        run('git', 'init', '--quiet', cwd=checkout)
        run('git', 'fetch', '--depth=1', sources['repository'], sources['revision'], cwd=checkout)
        run('git', '-c', 'core.autocrlf=false', 'checkout', '--quiet', '--detach', sources['revision'], cwd=checkout)
        dockerfile = Path(checkout) / 'package' / 'docker' / 'odoo' / 'Dockerfile'
        with dockerfile.open(encoding='utf-8') as original:
            if original.readline().strip() != 'FROM odoo:20.0':
                raise ValueError('La imagen base del Dockerfile de Lopior difiere de la revisada')
            pinned = f'FROM {sources["baseImage"]}\n' + original.read()
        dockerfile.write_text(pinned, encoding='utf-8', newline='\n')
        run('docker', 'build', '--file', str(dockerfile), '--tag', sources['image'], checkout, cwd=checkout)


if __name__ == '__main__':
    main()
