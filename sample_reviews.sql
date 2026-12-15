INSERT INTO supplier_reviews (supplier_id, quality, communication, comment)
SELECT supplier_id, 9, 5, 'Consistently high-grade material, quick replies' FROM suppliers WHERE name = 'Northwind Metals';
INSERT INTO supplier_reviews (supplier_id, quality, communication, comment)
SELECT supplier_id, 7, 4, 'Good packaging quality, occasional slow replies' FROM suppliers WHERE name = 'GreenPack Ltd';
INSERT INTO supplier_reviews (supplier_id, quality, communication, comment)
SELECT supplier_id, 5, 2, 'Hard to reach when shipments are delayed' FROM suppliers WHERE name = 'BlueLine Logistics';
INSERT INTO supplier_reviews (supplier_id, quality, communication, comment)
SELECT supplier_id, 8, 3, 'Parts meet spec, communication is average' FROM suppliers WHERE name = 'Apex Components';
