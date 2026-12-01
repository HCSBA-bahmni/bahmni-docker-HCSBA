{
    "name": "Farmacia HCSBA",
    "summary": "Apariencia HCSBA para la recepción de recetas",
    "version": "20.0.1.0.0",
    "depends": ["hospital_farmacia_fhir"],
    "data": ["views/farmacia.xml"],
    "assets": {"web.assets_backend": ["hcsba_farmacia/static/src/farmacia.scss"]},
    "installable": True,
    "license": "LGPL-3",
}
