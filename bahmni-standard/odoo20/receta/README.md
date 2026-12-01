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

Para desactivar el flujo, quitar la extensión de las dos configuraciones, volver a la imagen Next anterior y detener el mediador. Mantener Odoo en una imagen con los módulos ya instalados mientras se conserven sus datos. Una reversión de PostgreSQL desde el respaldo de corte requiere reconciliar las escrituras posteriores.
