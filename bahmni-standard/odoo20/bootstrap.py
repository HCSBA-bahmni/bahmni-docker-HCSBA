import os
import subprocess


MODULES = (
    'l10n_cl', 'sale_management', 'purchase', 'stock', 'bahmni_account',
    'bahmni_initializer', 'bahmni_product', 'bahmni_api_feed', 'bahmni_stock',
    'bahmni_purchase', 'bahmni_address_mapping', 'bahmni_sale', 'restful_api',
)


def main():
    password = os.environ['ODOO20_ADMIN_PASSWORD']
    if len(password) < 24 or password == os.environ['PASSWORD']:
        raise ValueError('Configure una clave de administrador propia de al menos 24 caracteres')
    entrypoint = ['/entrypoint.sh', 'odoo']
    subprocess.run([*entrypoint, '-d', 'odoo', '-i', ','.join(MODULES), '--without-demo',
                    '--stop-after-init', '--no-http'], check=True)
    configure = f"""
import os
required = {MODULES!r}
modules = env['ir.module.module'].search([('name', 'in', required), ('state', '=', 'installed')])
missing = set(required) - set(modules.mapped('name'))
if missing:
    raise RuntimeError('Faltan módulos en Odoo: ' + ', '.join(sorted(missing)))
params = env['ir.config_parameter']
key = 'hcsba.odoo20.bootstrap_done'
if not params.search_count([('key', '=', key)]):
    env.ref('base.user_admin').write({{'login': 'admin', 'password': os.environ['ODOO20_ADMIN_PASSWORD']}})
    env.ref('base.main_company').name = os.environ['ODOO20_COMPANY_NAME']
    params.create({{'key': key, 'value': '1'}})
    env.cr.commit()
"""
    subprocess.run([*entrypoint, 'shell', '-d', 'odoo', '--no-http'], input=configure,
                   encoding='utf-8', check=True)


if __name__ == '__main__':
    main()
