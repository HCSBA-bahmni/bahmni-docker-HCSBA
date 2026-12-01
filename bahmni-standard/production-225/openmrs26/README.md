# OpenMRS 2.6.15 en los ambientes HCSBA

Esta receta reproduce la revisión `openmrs26-dff4e93e62387842`, validada el 30 de noviembre de 2026. Incluye OpenMRS 2.6.15, Bahmni Core Chile 3.0.1-chile-2, EIS 0.3.0-hcsba.7, IPD 1.1.1-hcsba.5 y Next.js. En el corte se actualizó el esquema compartido una sola vez y se mantuvo la interfaz legacy en sus instalaciones. El POST de la entrega aprobó 15 de 15 casos.

## Paquete y fuentes

Las dos imágenes y los 49 módulos OMOD aprobados se descargan de la [release privada de HCSBA](https://github.com/HCSBA-bahmni/bahmni-docker-dev/releases/tag/openmrs26-dff4e93e62387842). [artifacts.json](artifacts.json) fija SHA-256, identificadores OCI y revisiones de fuentes. Para repetir el corte con los mismos binarios, usar los tar de la release. Los Dockerfiles y las fuentes fijadas sirven para reconstruir y generar una nueva revisión.

```sh
pkg=/ruta/privada/openmrs26
gh release download openmrs26-dff4e93e62387842 \
  --repo HCSBA-bahmni/bahmni-docker-dev --dir "$pkg"
python3 verify-artifacts.py "$pkg"
docker load -i "$pkg/candidata-openmrs-next.tar"
python3 verify-artifacts.py "$pkg" --loaded

# Usar un directorio nuevo para cada revisión y conservar el bind anterior.
tar -xf "$pkg/modulos-openmrs26.tar" -C "$pkg"
mkdir "$pkg/modules-26-core"
find "$pkg/modules-26" -maxdepth 1 -name '*.omod' ! -name 'eisidentity-*.omod' \
  -exec cp -t "$pkg/modules-26-core" -- {} +
find "$pkg/modules-26" -maxdepth 1 -name '*.omod' | wc -l
find "$pkg/modules-26-core" -maxdepth 1 -name '*.omod' | wc -l
```

Los dos conteos esperados son 49 y 48. Ejecutar el verificador con Python 3.11 o superior. Algunos Docker muestran el digest de configuración del manifiesto Linux/amd64 y otros el índice OCI, según el almacenamiento local de imágenes.

Para reconstruir OpenMRS a partir del paquete de módulos, ejecutar los Dockerfiles en este orden. El primero fija las imágenes proveedoras del WAR y de la distribución de Bahmni. El segundo incorpora los OMOD HCSBA y el ajuste de arranque.

```sh
docker build --platform linux/amd64 -f Dockerfile.base \
  -t hcsba/openmrs-26-lab:2.6.15-core-chile-90a431e "$pkg/modules-26"
docker build --platform linux/amd64 -f Dockerfile.release \
  -t hcsba/openmrs-26-rebuild:candidate "$pkg/modules-26"
```

Para reconstruir Next.js, usar el commit de `sources.next` con su Dockerfile. La candidata se construyó con `NEXT_PUBLIC_AUTH_MODE=openmrs`, `NEXT_PUBLIC_MPI_ADMISSION_MODE=integrated` y las rutas same-origin. Registrar los nuevos digests antes de ensayar un paquete reconstruido.

## Antes de la ventana

1. Inventariar todos los clientes activos del esquema y las instalaciones que lo usan. Comprobar las imágenes, rutas, capacidad de los hosts y archivos Compose efectivos de cada servicio. Conservar el proyecto Compose y el orden de sus archivos activos.
2. Guardar las imágenes anteriores por ID, los binds de módulos, la configuración, los formularios Form2 y los archivos clínicos que persisten fuera de SQL. Ensayar la restauración del respaldo en una base aislada.
3. Completar [release.env.example](release.env.example) en un archivo privado con los valores efectivos que ya usa OpenMRS. Las variables `DB_*` que incorpora el overlay deben coincidir con `OMRS_DB_*` del stack activo. Enlazar el directorio de módulos de la fase y revisar `docker compose config --quiet` con los overlays en orden.
4. Registrar las integraciones y los consumidores programados. Preparar el [ajuste versionado de AtomFeed](https://github.com/HCSBA-bahmni/bahmni_mediator_to_ips_latam/blob/fix/atomfeed-openmrs26/feed-mediator/OPENMRS26.md) y conservar los identificadores de fuente MPI.

En cada host, incorporar el overlay al final de su combinación vigente. Este ejemplo muestra dos archivos activos antes del overlay. Agregar los demás archivos en el mismo orden que usa el servicio.

```sh
compose=(docker compose --project-directory "$stack_dir" -p "$project" \
  --env-file "$stack_env" --env-file "$release_env" \
  -f "$base_compose" -f "$site_overlay" -f "$recipe/docker-compose.openmrs26.yml")
"${compose[@]}" config --quiet
"${compose[@]}" up -d --no-deps --no-build --pull never openmrs
```

## Corte compartido

1. Cerrar el acceso clínico al público y pausar en todos los hosts OpenMRS y sus consumidores programados, incluidos reportes y AtomFeed. Copiar el checkpoint del feed con el proceso detenido y verificar su SHA-256. Antes del respaldo final, comprobar en MySQL que desaparecieron los escritores de `openmrs` y `eis_identity`.
2. Tomar un respaldo final consistente de ambos esquemas con rutinas, triggers y eventos. Validar la compresión, registrar el SHA-256 y conservar el respaldo en el almacén privado.

```sh
set -o pipefail
umask 077
mysqldump --defaults-extra-file="$DBA_CNF" --single-transaction --quick \
  --set-gtid-purged=OFF --no-tablespaces --routines --triggers --events --hex-blob \
  --add-drop-database --databases openmrs eis_identity | gzip -1 > "$backup"
gzip -t "$backup"
sha256sum "$backup"
```

3. Arrancar solo OpenMRS en el host elegido para migrar. Agregar [docker-compose.openmrs26.yml](docker-compose.openmrs26.yml) al final de la composición efectiva. En el archivo privado usar `HIS_OPENMRS_AUTO_UPDATE=true` y `HIS_OPENMRS_MODULES_DIR` apuntando a `modules-26-core`. Recrear únicamente `openmrs` con `up -d --no-deps --no-build --pull never openmrs`.
4. Verificar que Liquibase termine y libere el candado. En la entrega original el conteo pasó de 1.859 a 1.908. Detener de nuevo OpenMRS antes de la fase SQL, aplicar la atribución histórica y verificar cero conflictos y huérfanos. Revisar los agregados de cada entorno antes de continuar.

```sh
mysql --defaults-extra-file="$DBA_CNF" --batch openmrs < migrar-episodios.sql
mysql --defaults-extra-file="$DBA_CNF" --batch openmrs < guardas-openmrs26.sql
mysql --defaults-extra-file="$DBA_CNF" --batch openmrs < verificar-esquema.sql
```

5. Arrancar el host migrador con `modules-26`. En los otros hosts del esquema compartido usar `HIS_OPENMRS_AUTO_UPDATE=false`. Usar `modules-26` donde estaba desplegado EIS y `modules-26-core` para la instalación legacy que operaba sin ese módulo. Verificar sesión en todos los hosts y FHIR R4 con `AuditEvent` y `Provenance` donde corresponde.
6. En el host Next.js, añadir [docker-compose.openmrs26-next.yml](docker-compose.openmrs26-next.yml) después de los overlays vigentes de Next.js para recrear solo `bahmni-next-web`. Mantener el origen, la sesión, el modo MPI integrado y la configuración efectiva de la entrega.
7. Hacer la verificación inicial de imágenes y servicios desde los accesos permitidos. El gateway MPI necesita llegar desde su contenedor al GET de sesión en el proxy mientras dure el mantenimiento. Reabrir el ingreso y reanudar los servicios con sus checkpoints. Ejecutar la pauta POST sobre el ambiente objetivo. Incluir Next.js, alta/edición/visita sintéticas, Form2, IPD, EIS, FHIR, MPI/OpenHIM, Pabellón, Pediatría, reportes legacy y AtomFeed. Usar fichas sintéticas que no impliquen consultas a identidad nacional.

## Reversión

Antes de reabrir, ante una falla crítica mantener el acceso en mantenimiento y detener todos los candidatos y escritores. Verificar el respaldo final y preservar una copia de diagnóstico. Restaurar juntos `openmrs` y `eis_identity`, y volver a las imágenes y configuraciones anteriores con sus rutas originales. Confirmar versión, esquema, sesión y lecturas en cada instancia antes de reanudar los consumidores desde los checkpoints. Si el tráfico ya se reabrió, conciliar primero las escrituras posteriores al corte.
