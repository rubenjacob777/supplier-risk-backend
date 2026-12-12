INSERT INTO suppliers (name, category, location) VALUES
('Apex Components', 'Electronics', 'Bengaluru'),
('Northwind Metals', 'Raw Materials', 'Pune'),
('BlueLine Logistics', 'Transport', 'Mumbai'),
('GreenPack Ltd', 'Packaging', 'Chennai'),
('Sunrise Textiles', 'Textiles', 'Surat');

INSERT INTO orders (supplier_id, order_date, promised_date, delivered_date, quantity, amount) VALUES
(1, '2026-01-05', '2026-01-15', '2026-01-14', 500, 25000.00),
(1, '2026-02-01', '2026-02-10', '2026-02-18', 300, 15000.00),
(2, '2026-01-12', '2026-01-25', '2026-01-25', 1000, 80000.00),
(3, '2026-02-03', '2026-02-12', '2026-02-20', 200, 12000.00),
(4, '2026-02-10', '2026-02-20', '2026-02-19', 750, 30000.00);
