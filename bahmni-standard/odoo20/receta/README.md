# Receta interna y Farmacia HCSBA

El flujo guarda la receta en OpenMRS desde Consulta en Next.js. El mediador lee AtomFeed y entrega el `MedicationRequest` a Farmacia de Odoo 20. El filtro acepta las recetas internas y los cambios sobre órdenes de ese mismo origen. La configuración inicial deja desactivada la emisión SNRE externa.

Los repositorios privados y sus revisiones están en [sources.json](sources.json). Los estilos HCSBA de Farmacia están en `hcsba_farmacia` y se aplican a la bandeja y al formulario.

Para armar las imágenes, el Dockerfile de Odoo recibe los cinco directorios de add-ons en el contexto `lopior_addons`. El Dockerfile del mediador recibe su fuente en el contexto `lopior_mediador`. Next.js usa `NEXT_PUBLIC_RECETA_ENABLED=true`, el secreto de build `receta_package` y `RECETA_PACKAGE_SHA256`.

El despliegue de Odoo usa `compose.farmacia.yml`. Instalar `hcsba_farmacia` sin datos de demostración durante una pausa de Odoo, con respaldo verificado de PostgreSQL y del filestore. El proxy público conserva el acceso web y la API FHIR de Farmacia se consume por la red interna.

Publicar [la extensión clínica](extension-clinical.json) en las configuraciones de Consulta por defecto y por programa. Resolver sus unidades con el catálogo OpenMRS del entorno. Empaquetar los dos JSON resultantes con `Dockerfile.config` sobre la imagen de configuración vigente para conservar la pestaña al recrear el servicio. El acceso inicial requiere el privilegio `app:clinical:recetaSnreTab`.

El mediador requiere una cuenta OpenMRS de lectura, una clave FHIR del grupo Técnico de farmacia y un directorio privado persistente para el cursor. Aplicar `marcar` antes de la primera activación. Supervisar la cola y rotar la clave de Odoo antes de su vencimiento.

El diccionario de OpenMRS debe incluir [Receta SNRE, número](metadata/concepts/receta_snre.csv). El componente lo consulta al mostrar «En Bahmni», incluso para indicaciones internas. El CSV conserva el UUID del concepto y puede aplicarse con Initializer.

## Piloto de clasificación TFC

[tfc-piloto.json](tfc-piloto.json) fija el vínculo aprobado de **Paracetamol 500 mg comprimido** con el código TFC `686341000167108` en la edición 4.9 del 27 de octubre de 2026. Se verificaron el principio activo, la concentración y la forma farmacéutica contra los catálogos de origen y HCSBA. Se conserva el UUID Drug que usa Farmacia. Paracetamol 650 mg comprimido permanece disponible para receta interna sin ese vínculo.

1. Construir una imagen Next que incluya la revisión del piloto con el paquete privado de [sources.json](sources.json). El build valida el SHA-256 de la tabla del paquete y publica la porción requerida a través de `/bahmni/api/receta-tfc`. Comprobar la respuesta de esa URL a través del proxy del entorno antes de activar el vínculo en OpenMRS.
2. Copiar el contenido de `tfc-piloto.json` a `bahmniClinicalRecetaSnre.extensionParams.tfcLocal` en ambas configuraciones de Consulta, preservando las unidades. Empaquetar la configuración con `Dockerfile.config` y guardar las imágenes y extensiones anteriores.
3. Con la nueva imagen y configuración activas, verificar en OpenMRS el Drug esperado de Paracetamol 500 mg y guardar sus referencias previas. Reutilizar o crear la fuente `TFC` con UUID `c1fc0000-0000-4000-8000-000000000002`, código HL7 `TFC` e identificador `https://terminologias.cl/tfc`. Reutilizar o crear el `conceptreferenceterm` en esa fuente con código `686341000167108` y nombre `paracetamol 500 mg comprimido`. Si falta el vínculo, enviar un `POST /openmrs/ws/rest/v1/drugreferencemap` con `drug`, `conceptReferenceTerm` y `conceptMapType` iguales a los UUID del Drug, del término y del tipo `SAME-AS`. Verificar por relectura que el vínculo es único y que se conservaron las demás referencias.
4. Para revertir el catálogo, restaurar la colección anterior de `drugReferenceMaps` mediante `POST /openmrs/ws/rest/v1/drug/{uuid}`. En una instalación que partió sin referencias, se restaura con `{"drugReferenceMaps":[]}` tras verificar que el vínculo del piloto es el único. Después restaurar las extensiones y la imagen Next. La fuente y el término pueden quedar disponibles sin vincularse al catálogo.

El piloto resuelve la clasificación del medicamento aprobado con la tabla del paquete. Para habilitar la búsqueda o la importación general de TFC, se requiere el RF2 autorizado y un servicio terminológico FHIR de la misma edición.

En desarrollo HCSBA se puede probar el vínculo en línea con la edición TFC del 8 de abril de 2026 que publica Snowstorm en `.207`. Para habilitarlo, fijar `tfcEnLinea: true` junto a `tfcLocal` en ambas extensiones y pasar `TFC_SEARCH_ORIGIN=http://10.68.174.207:8080` a Next.js. El buscador del centro usa la versión FHIR `http://snomed.info/sct/1121951000167102/version/20260408` para el medicamento vinculado del piloto. El guardado conserva su Drug de OpenMRS. Se mantiene desactivada la importación automática.

La edición de abril modela la condición de venta, el estado de prescripción y la comercialización mediante atributos que difieren de la edición de octubre. Cambiar la versión requiere validar el contrato contra el RF2 correspondiente. Para volver al piloto con la tabla local, retirar `tfcEnLinea` de ambas extensiones y la variable de Next.js.

### Laboratorio del catálogo completo

Levantar Snowstorm completo con `docker compose -p hcsba-tfc-lab -f compose.tfc-lab.yml up -d` desde este directorio. La API atiende en `http://127.0.0.1:18091/fhir` por defecto. El índice queda en el volumen del proyecto y la API de Elasticsearch sólo es accesible dentro de su red. Este laboratorio no usa OpenMRS ni publica rutas en el proxy del HIS.

Comprobar el arranque con `GET /fhir/metadata` y el encabezado `Accept: application/fhir+json`. El `CapabilityStatement` debe declarar FHIR R4, `CodeSystem/$lookup` y `ValueSet/$expand`. Para una prueba de arranque sin datos, se puede reducir la memoria mediante `TFC_ES_JAVA_OPTS`, `TFC_SNOWSTORM_XMS` y `TFC_SNOWSTORM_XMX`. Usar las asignaciones predeterminadas para preparar la primera carga de RF2.

Solicitar al Centro Nacional de Publicación la TFC 4.9 del 27 de octubre de 2026, el manifiesto o hash de entrega y las ediciones de SNOMED CT de las que depende. Si se recibe otra edición, regenerar y verificar su tabla desde el mismo RF2 en lugar de reutilizar la del piloto. Mantener los archivos e índices fuera de Git. Seguir el procedimiento de Snowstorm para cargar extensiones con la fecha de dependencia declarada en el RF2. Cargar también la edición española de apoyo que corresponde a esa instalación. [Canal MINSAL para solicitar RF2](https://github.com/Minsal-CL/eis/blob/main/input/pagecontent/terminologias.md#snomed-ct) · [Importación de extensiones en Snowstorm](https://github.com/IHTSDO/snowstorm/blob/master/docs/updating-snomed-and-extensions.md)

Antes de conectar el laboratorio a una instancia de Receta, comprobar `CodeSystem/$lookup` con el código piloto y la versión explícita, y `ValueSet/$expand` para los conjuntos de medicamentos clínicos y productos comerciales de esa edición. Comparar el código, la forma y la clasificación esperados con la tabla regenerada. El vínculo de cada Drug de HCSBA sigue requiriendo verificar ingrediente, concentración y presentación.

Para desactivar el flujo, quitar la extensión de las dos configuraciones, volver a la imagen Next anterior y detener el mediador. Mantener Odoo en una imagen con los módulos ya instalados mientras se conserven sus datos. Una reversión de PostgreSQL desde el respaldo de corte requiere reconciliar las escrituras posteriores.
