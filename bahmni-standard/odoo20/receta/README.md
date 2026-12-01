# Receta interna y Farmacia HCSBA

El flujo guarda la receta en OpenMRS desde Consulta en Next.js. El mediador lee AtomFeed y entrega el `MedicationRequest` a Farmacia de Odoo 20. El filtro acepta las recetas internas y los cambios sobre órdenes de ese mismo origen. La configuración inicial deja desactivada la emisión SNRE externa.

Los repositorios privados y sus revisiones están en [sources.json](sources.json). Los estilos HCSBA de Farmacia están en `hcsba_farmacia` y se aplican a la bandeja y al formulario.

Para armar las imágenes, el Dockerfile de Odoo recibe los cinco directorios de add-ons en el contexto `lopior_addons`. El Dockerfile del mediador recibe su fuente en el contexto `lopior_mediador`. Next.js usa `NEXT_PUBLIC_RECETA_ENABLED=true`, el secreto de build `receta_package` y `RECETA_PACKAGE_SHA256`.

El despliegue de Odoo usa `compose.farmacia.yml`. Instalar `hcsba_farmacia` sin datos de demostración durante una pausa de Odoo, con respaldo verificado de PostgreSQL y del filestore. El proxy público conserva el acceso web y la API FHIR de Farmacia se consume por la red interna.

Publicar [la extensión clínica](extension-clinical.json) en las configuraciones de Consulta por defecto y por programa. Resolver sus unidades con el catálogo OpenMRS del entorno. Empaquetar los dos JSON resultantes con `Dockerfile.config` sobre la imagen de configuración vigente para conservar la pestaña al recrear el servicio. El acceso inicial requiere el privilegio `app:clinical:recetaSnreTab`.

El mediador requiere una cuenta OpenMRS de lectura, una clave FHIR del grupo Técnico de farmacia y un directorio privado persistente para el cursor. Aplicar `marcar` antes de la primera activación. Supervisar la cola y rotar la clave de Odoo antes de su vencimiento.

El diccionario de OpenMRS debe incluir [Receta SNRE, número](metadata/concepts/receta_snre.csv). El componente lo consulta al mostrar «En Bahmni», incluso para indicaciones internas. El CSV conserva el UUID del concepto y puede aplicarse con Initializer.

La clasificación TFC requiere la fuente `TFC`, un mapeo `SAME-AS` entre cada Drug existente y su presentación exacta, y un servicio terminológico FHIR de la misma edición que la tabla TFC del paquete. Validar principio activo, concentración y forma farmacéutica antes de aprobar cada mapeo. Conservar el UUID Drug de HCSBA para mantener el enlace utilizado en Farmacia.

Para desactivar el flujo, quitar la extensión de las dos configuraciones, volver a la imagen Next anterior y detener el mediador. Mantener Odoo en una imagen con los módulos ya instalados mientras se conserven sus datos. Una reversión de PostgreSQL desde el respaldo de corte requiere reconciliar las escrituras posteriores.
