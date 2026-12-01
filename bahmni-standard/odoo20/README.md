# Odoo 20 como base para Bahmni HCSBA

Esta receta instala Odoo 20 con los módulos Bahmni de Lopior, PostgreSQL 16 propio y una base inicial vacía. Se ejecuta como proyecto Compose `hcsba-odoo20`, en paralelo con cualquier ERP anterior. Las fuentes de Odoo y su imagen base se fijan en [sources.json](sources.json). PostgreSQL y nginx usan imágenes por digest en [compose.yml](compose.yml).

## Instalación

Se requiere Git, Python 3.10 o posterior y Docker Compose v2. Verificar el espacio disponible dentro del almacenamiento de Docker para las imágenes y los volúmenes de PostgreSQL y Odoo. Desde esta carpeta, copiar `.env.example` a `.env` y completar `ODOO20_DB_PASSWORD` y `ODOO20_ADMIN_PASSWORD` con dos claves distintas. Se recomiendan claves generadas de 36 bytes en formato Base64 URL seguro. En Linux, proteger `.env` con `chmod 600 .env`. El archivo se excluye de Git.

```sh
python3 build.py
docker compose config --quiet
docker compose up -d --wait --wait-timeout 180
python3 verify.py
```

En Windows, usar `python` con los mismos scripts. El primer arranque crea `odoo`, instala los módulos Bahmni de ventas, compras, inventario e integración REST, instala `l10n_cl` y configura la cuenta inicial `admin`. Los reinicios reutilizan PostgreSQL y filestore. Cambiar la contraseña desde Odoo para rotarla y actualizar el valor privado que usa el verificador.

`build.py` descarga la revisión exacta de Lopior y fija la imagen base antes de ejecutar el Dockerfile. Para repetir un despliegue con el mismo binario, conservar la imagen de la revisión aprobada con `docker save`, registrar su SHA-256 e ID de Docker y recuperarla con `docker load`. Una reconstrucción desde fuentes vuelve a resolver las dependencias que declare el Dockerfile de Lopior.

## Acceso y reversión

El proxy publica `http://127.0.0.1:18069/web/login` en el host. Para administración remota, abrir un túnel SSH hacia `127.0.0.1:18069` del servidor. Si el puerto local ya está ocupado, usar `ssh -N -L 18071:127.0.0.1:18069 usuario@servidor` y abrir `http://127.0.0.1:18071/web/login`. Se puede comprobar esa sesión con `python3 verify.py --port 18071 --env-file /ruta/privada/odoo20.env`.

`docker compose stop` detiene esta instalación conservando sus volúmenes. Para retomar, ejecutar `docker compose up -d --wait`. Registrar previamente los IDs de los contenedores del Bahmni vigente para comprobar que la instalación paralela los conserva. Para trasladar esta instancia, conservar juntos un respaldo de PostgreSQL y el filestore.

## Integración y migración de datos

El paquete instala el receptor REST Bahmni. La conexión automática a OpenMRS requiere configurar Odoo Connect en una ventana coordinada. El piloto local probó el conector [de Lopior en `8f060d7`](https://github.com/Lopior2/openerp-atomfeed-service-odoo19/tree/8f060d7254668a68c06193f49f984fba89f17b2e) en modo REST y con una sola tarea de encuentros sintéticos. Antes de habilitar un consumidor en un ambiente compartido, verificar su cuenta técnica, catálogo, cursor inicial y cuáles eventos le corresponden. El cron de Odoo se deja deshabilitado en esta receta.

Un cambio desde Odoo 16 requiere una migración de datos y validaciones específicas de catálogo, stock, caja y facturación. La configuración fiscal de cada instalación se completa después de instalar la base.

## Corte de desarrollo HCSBA .225

El corte conserva el puerto 8069 con HTTPS en la IP de desarrollo y dirige el virtual host ERP de Bahmni al nuevo proxy. La base PostgreSQL, el filestore y la imagen anteriores quedan disponibles para reversión. El perfil `odoo16-rollback` reserva los servicios anteriores para una recuperación explícita.

`catalogo-odoo16.sql` exporta los productos identificados por UUID e `importar-catalogo.py` los traslada por el ORM de Odoo 20. El proceso preserva el código, el precio, la categoría y la unidad. Las tres plantillas de demostración de punto de venta sin UUID quedan en el respaldo. La receta exige productos con la unidad estándar y variantes únicas, condiciones observadas en este entorno.

Antes de utilizar `corte-erp225.py`, preparar un `pg_dump` y un respaldo de filestore verificados, ejecutar la importación en modo de prueba, aplicar el traslado y revisar los conteos. El script recibe `--bahmni`, `--backup` y `--ca`. `prepare` valida Compose, nginx y Apache. `apply` cambia el ERP y verifica ambos accesos y la salud de Next.js. `rollback` restaura las configuraciones respaldadas y vuelve a iniciar el proyecto anterior si se necesita revertir el cambio.

### Odoo Connect de catálogo

`compose.atomfeed225.yml` agrega el conector de Lopior en Tomcat 10.1 a las otras dos composiciones. `preparar-atomfeed225.py` verifica el WAR de `8f060d7` por SHA-256 y prepara el archivo de configuración. La cuenta ya configurada de OpenMRS se toma de su `.env` privado. La cuenta técnica de Odoo se toma de `.atomfeed225/odoo-account.env` con los campos `LOGIN` y `PASSWORD`. Asignarle el acceso interno y el grupo `bahmni_api_feed.group_bahmni_integration`, que permite actualizar el catálogo. `.atomfeed225` alberga el WAR preparado y la configuración privada.

Descargar `connector.war` de la [release privada HCSBA](https://github.com/HCSBA-bahmni/bahmni-docker-dev/releases/tag/odoo-connect-8f060d7-odoo20-catalogo).

Arrancar primero el conector con `--initialize-only` para que Liquibase cree los diarios con las tareas detenidas. Comprobar que los cursores originales existen en los feeds de OpenMRS y copiar las tres posiciones a `markers` en la base de Odoo 20. Luego preparar el mismo WAR sin `--initialize-only` y recrear el conector. El empaquetado activa únicamente laboratorios, medicamentos y servicios vendibles. Los cursores y los fallos quedan en la base nueva. Al ejecutar una reversión, el script detiene también este conector.
