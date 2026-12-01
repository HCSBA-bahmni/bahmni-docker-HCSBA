import argparse
import hashlib
import os
from pathlib import Path
import re
from zipfile import ZipFile


TRIGGERS = (
    'openerpLabTestFeedJobTrigger', 'openerpDrugFeedQuartzJobTrigger', 'openerpSaleableFeedJobTrigger',
)
WAR_SHA256 = 'b6294384d445a7dd6ac8d62a1c0b0c65dea07ca52b08166380458e9d31b97cf9'


def settings(path):
    values = {}
    for line in path.read_text().splitlines():
        name, separator, value = line.partition('=')
        if separator:
            values[name] = value.strip().strip('"').strip("'")
    return values


def main():
    parser = argparse.ArgumentParser(description='Empaqueta Odoo Connect de catálogo para .225')
    parser.add_argument('war', type=Path)
    parser.add_argument('--bahmni-env', type=Path, required=True)
    parser.add_argument('--initialize-only', action='store_true')
    args = parser.parse_args()
    with args.war.open('rb') as file:
        if hashlib.file_digest(file, 'sha256').hexdigest() != WAR_SHA256:
            raise ValueError('El WAR de Odoo Connect difiere del binario verificado')

    os.umask(0o077)
    root = Path(__file__).resolve().parent
    output = root / '.atomfeed225'
    output.mkdir(mode=0o700, exist_ok=True)
    local = settings(root / '.env')
    bahmni = settings(args.bahmni_env)
    technical = settings(output / 'odoo-account.env')
    folder = 'WEB-INF/classes/'
    with ZipFile(args.war) as source:
        props = source.read(folder + 'erp-atomfeed.properties').decode('ascii').replace(
            'http://localhost:8050/openmrs', 'http://openmrs:8080/openmrs',
        )
        jdbc = 'jdbc:postgresql://db:5432/odoo'
        overrides = {'jdbc.url': jdbc, 'jdbc.password': local['ODOO20_DB_PASSWORD'],
                     'spring.datasource.url': jdbc, 'spring.datasource.password': local['ODOO20_DB_PASSWORD'],
                     'openerp.host': 'hcsba-odoo20-odoo-1', 'openerp.user': technical['LOGIN'],
                     'openerp.password': technical['PASSWORD'], 'openmrs.user': bahmni['OPENMRS_ATOMFEED_USER'],
                     'openmrs.password': bahmni['OPENMRS_ATOMFEED_PASSWORD'], 'scheduler.initial.delay': '5000'}
        for key, value in overrides.items():
            property_value = value.replace('\\', '\\\\').replace('\n', '\\n').replace('\r', '\\r')
            props, count = re.subn(rf'^{re.escape(key)}=.*$', lambda _: f'{key}={property_value}', props, flags=re.M)
            if count != 1:
                raise ValueError(f'Propiedad inesperada en el conector: {key}')
        (output / 'connector.properties').write_text(props, encoding='latin-1')

        jobs_path = folder + 'jobs-context.xml'
        jobs = source.read(jobs_path).decode('utf-8')
        start = jobs.index('<list>', jobs.index('<bean name="beansFactory"'))
        end = jobs.index('</list>', start)
        enabled = '' if args.initialize_only else ''.join(f'<ref bean="{name}"/>' for name in TRIGGERS)
        jobs = jobs[:start] + '<list>' + enabled + jobs[end:]
        web_path = 'WEB-INF/web.xml'
        web = re.sub(rb'<listener>\s*<listener-class>ch\.qos\.logback\.classic\.servlet\.LogbackServletContextListener</listener-class>\s*</listener>',
                     b'', source.read(web_path))
        mvc_path = 'WEB-INF/spring/openerpmvc-config.xml'
        mvc = source.read(mvc_path).replace(b'<context:component-scan base-package="org.ict4h.atomfeed.spring.resource"/>', b'')
        log_path = folder + 'logback.xml'
        auth_log = b'<logger name="org.bahmni.webclients.openmrs.OpenMRSLoginAuthenticator" level="WARN"/>'
        log = re.sub(rb'<root level="[^"]+">', auth_log + b'\n    <root level="INFO">', source.read(log_path))
        patches = {jobs_path: jobs.encode(), web_path: web, mvc_path: mvc, log_path: log}
        crafted = output / 'connector.war.part'
        with ZipFile(crafted, 'w') as target:
            for entry in source.infolist():
                target.writestr(entry, patches[entry.filename] if entry.filename in patches else source.read(entry))
            target.writestr(folder + 'atomfeed.properties', 'atomdb.default_schema=public\n')
        crafted.replace(output / 'connector.war')


if __name__ == '__main__':
    main()
