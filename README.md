# Bahmni Docker

## Cutover de Administración a Next

El proxy admite el define opt-in `NEXT_ADMIN_AUDIT_LOG`. Con el define activo,
`/bahmni/admin` se sirve desde `bahmni-next-web` y
`/bahmni/admin-legacy` conserva el frontend Angular real. El alias legacy está
declarado antes de la regla general para evitar captura o loops.

Desde `bahmni-standard`:

```powershell
$env:NEXT_PROXY_DEFINES='-D NEXT_ADMIN_AUDIT_LOG'
docker compose up -d --force-recreate proxy
.\test-admin-cutover.ps1
```

Rollback independiente, recreando únicamente el proxy:

```powershell
$env:NEXT_PROXY_DEFINES=''
docker compose up -d --force-recreate proxy
```

La variable vacía es el valor seguro por defecto y mantiene Administración
completamente en legacy.

Refer this [Wiki Page](https://bahmni.atlassian.net/wiki/spaces/BAH/pages/299630726/Running+Bahmni+on+Docker) for Running Bahmni on Docker for detailed instructions.

## Running Bahmni LITE or STANDARD using docker compose: 
1. Navigate to the relevant subfolder for your desired configuration. For example: `cd bahmni-lite`.
2. Execute the script: `./run-bahmni.sh`. This script provides various options such as start, stop, view logs, pull updates, reset, etc.
3. Before executing the above commands, ensure that your `.env` file in the sub-folder is correctly configured with the appropriate PROFILE.

Alternatively, if you wish to use docker compose commands directly, you can use the --env-file option to pass the environment variables files:
```shell
docker compose up --env-file .env
```

## Environment Variable Configuration For Bahmni Lite
The `.env` and `.env.dev` files are used for configuring environment variables for the Bahmni Lite Docker setup. 

The `.env` file points to the `1.0.0` image tag, which represents the stable and tested version of Bahmni Lite v1.0.0. We recommend using these images for production purposes. 
The `.env.dev` file points to the `latest` image version, which provides the most recent updates for development and testing purposes.

- By default `run-bahmni.sh` script runs with the `.env`, that uses the `1.0.0` images
```shell
run-bahmni.sh
```

- Instead if you wish to use the `latest` images, run the `run-bahmni.sh` script with the argument `.env.dev`
```shell
run-bahmni.sh .env.dev
```

- Additionally, you have the flexibility to create your own environment variable configuration. To do this, create a custom a `.env` file (eg: `.env.local`) and run the run-bahmni.sh script with the `.env.local` argument:
```shell
run-bahmni.sh .env.local
```

Please choose the appropriate environment variables file based on your requirements and make sure the respective `.env` or `.env-dev` file is properly configured before running the commands.

For detailed instructions and further information, please refer to the [Wiki Page](https://bahmni.atlassian.net/wiki/spaces/BAH/pages/299630726/Running+Bahmni+on+Docker) mentioned above.

## QA compartido del HIS HCSBA

El paquete [his-qa-release](skills/his-qa-release/SKILL.md) incluye el flujo PRE/POST, referencias y plantillas para QA de desarrollos y entregas a `.225`. Consultar la [guía para contribuyentes](skills/his-qa-release/references/contributors.md) para instalar la skill completa y ejecutar el harness mantenido en `bahmni-nextjs-hcsba`. Conservar informes y datos de prueba en una carpeta privada fuera de Git.

La [base de Odoo 20](bahmni-standard/odoo20/README.md) instala el ERP con los módulos Bahmni en un proyecto Compose independiente.
