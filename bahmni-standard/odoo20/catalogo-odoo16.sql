SELECT json_build_object(
    'categories', (SELECT json_agg(json_build_object('id', id, 'name', name, 'parent', parent_id) ORDER BY id) FROM product_category),
    'products', (SELECT json_agg(json_build_object(
        'uuid', pp.uuid, 'name', pt.name, 'category', pt.categ_id,
        'type', pt.detailed_type, 'price', pt.list_price,
        'sale', pt.sale_ok, 'purchase', pt.purchase_ok,
        'active', pt.active AND pp.active, 'code', pp.default_code,
        'barcode', pp.barcode, 'drug', pt.drug, 'tracking', pt.tracking,
        'uom', pt.uom_id, 'purchase_uom', pt.uom_po_id
    ) ORDER BY pp.id) FROM product_product pp JOIN product_template pt ON pt.id=pp.product_tmpl_id WHERE pp.uuid IS NOT NULL),
    'without_uuid', (SELECT count(*) FROM product_product WHERE uuid IS NULL)
);
