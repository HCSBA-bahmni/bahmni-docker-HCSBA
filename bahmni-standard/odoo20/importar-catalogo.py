import json


# The deployment runner injects CATALOG and APPLY before executing this file in Odoo shell.
def import_catalog(env, catalog):
    categories = {row['id']: row for row in catalog['categories']}
    products = catalog['products']
    uuids = {row['uuid'] for row in products}
    if len(uuids) != len(products):
        raise ValueError('El origen contiene UUID de producto repetidos')
    if any(row['uom'] != 1 or row['purchase_uom'] != 1 for row in products):
        raise ValueError('El catálogo incluye unidades que esta receta no puede trasladar')

    category_model = env['product.category'].with_context(lang='en_US')
    resolved = {}

    def category(source_id):
        if not source_id:
            return False
        if source_id in resolved:
            return resolved[source_id]
        source = categories[source_id]
        name = source['name']
        parent_id = category(source['parent'])
        if name == 'All' and not parent_id:
            resolved[source_id] = False
            return False
        if name == 'Saleable' and not parent_id:
            name = 'Goods'
        found = category_model.search([('name', '=', name), ('parent_id', '=', parent_id)])
        if len(found) > 1:
            raise ValueError(f'Categoría ambigua: {name}')
        if not found:
            found = category_model.create({'name': name, 'parent_id': parent_id})
        resolved[source_id] = found.id
        return found.id

    model = env['product.product'].with_context(active_test=False, lang='en_US', tracking_disable=True)
    existing = model.search([('uuid', 'in', sorted(uuids))])
    by_uuid = {item.uuid: item for item in existing}
    if len(existing) != len(by_uuid):
        raise ValueError('El destino contiene UUID de producto repetidos')
    units = env.ref('uom.product_uom_unit').id
    available_types = {'product', 'consu', 'service'}
    missing = []
    for row in products:
        if row['type'] not in available_types:
            raise ValueError(f"Tipo de producto fuera de alcance: {row['type']}")
        values = {'uuid': row['uuid'], 'name': row['name']['en_US'], 'categ_id': category(row['category']),
                  'type': 'consu' if row['type'] == 'product' else row['type'],
                  'is_storable': row['type'] == 'product', 'uom_id': units,
                  'list_price': row['price'], 'sale_ok': bool(row['sale']), 'purchase_ok': bool(row['purchase']),
                  'active': row['active'], 'default_code': row['code'] or False, 'barcode': row['barcode'] or False,
                  'drug': bool(row['drug'])}
        if row['tracking'] not in ('none', None):
            values['tracking'] = row['tracking']
        if row['uuid'] in by_uuid:
            by_uuid[row['uuid']].write(values)
        else:
            missing.append(values)
    if missing:
        model.create(missing)
    verified = len(model.search([('uuid', 'in', sorted(uuids))]))
    if verified != len(products):
        raise RuntimeError('El total de productos en destino difiere del origen')
    return {'products': verified, 'created': len(missing), 'updated': len(existing),
            'without_uuid': catalog['without_uuid']}


result = import_catalog(env, CATALOG)
if APPLY:
    env.cr.commit()
else:
    env.cr.rollback()
print('CATALOGO=' + json.dumps({**result, 'committed': APPLY}))
