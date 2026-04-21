INSERT INTO inventory (product_id, date, opening_stock, stock_left)
SELECT
    p.product_id,
    date('now', '-' || d || ' days') AS date,

    p.current_stock,

    p.current_stock - IFNULL(SUM(s.stock_purchased), 0)

FROM products p
JOIN (
    SELECT 0 AS d UNION ALL
    SELECT 1 UNION ALL
    SELECT 2 UNION ALL
    SELECT 3 UNION ALL
    SELECT 4 UNION ALL
    SELECT 5 UNION ALL
    SELECT 6
) days

LEFT JOIN sales s
    ON s.product_id = p.product_id
    AND date(s.date_time) = date('now', '-' || d || ' days')

GROUP BY p.product_id, d;


INSERT INTO sales (product_id, date_time, stock_purchased)
SELECT
    ABS(RANDOM()) % 20 + 1,
    datetime('now', '-' || d || ' days', '+' || (ABS(RANDOM()) % 14 + 8) || ' hours'),
    ABS(RANDOM()) % 5 + 1
FROM (
    SELECT 0 AS d UNION ALL
    SELECT 1 UNION ALL
    SELECT 2 UNION ALL
    SELECT 3 UNION ALL
    SELECT 4 UNION ALL
    SELECT 5 UNION ALL
    SELECT 6
) days,
(
    SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3 UNION ALL SELECT 4 UNION ALL
    SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7 UNION ALL SELECT 8 UNION ALL
    SELECT 9 UNION ALL SELECT 10
) sales_per_day;


INSERT INTO products (product_name, category, price, current_stock) VALUES
('India Gate Basmati Rice 1kg', 'Grains', 50, 12),
('Aashirvaad Atta Wheat Flour 1kg', 'Grains', 45, 10),
('Amul Milk 500ml', 'Dairy', 30, 9),
('Amul Butter 100g', 'Dairy', 120, 8),
('Suguna Eggs (1 Piece)', 'Poultry', 6, 15),
('Licious Chicken 1kg', 'Meat', 220, 7),
('Shimla Apples 1kg', 'Fruits', 150, 6),
('Bananas', 'Fruits', 40, 11),
('Fresh Tomatoes 1kg', 'Vegetables', 30, 9),
('Fresh Potatoes 1kg', 'Vegetables', 25, 13),
('Fresh Onions 1kg', 'Vegetables', 28, 11),
('Tata Sugar 1kg', 'Grocery', 42, 8),
('Tata Salt 1kg', 'Grocery', 20, 14),
('Fortune Sunflower Oil 1L', 'Grocery', 160, 7),
('Britannia Good Day Biscuits 100g', 'Snacks', 25, 10),
('Lays Classic Salted Chips 50g', 'Snacks', 20, 10),
('Coca-Cola Soft Drink 750ml', 'Beverages', 35, 9),
('Tata Tea Gold 250g', 'Beverages', 180, 6),
('Nescafe Classic Coffee 100g', 'Beverages', 220, 5),
('Lux Soap 100g', 'Personal Care', 35, 12);


-- -------------------------------------------------------------------------------

INSERT INTO sales (product_id, date_time, stock_purchased) VALUES
-- 2026-03-18
(3, '2026-03-18 09:10:00', 2),
(5, '2026-03-18 09:45:00', 6),
(10, '2026-03-18 10:20:00', 3),
(8, '2026-03-18 11:05:00', 4),
(15, '2026-03-18 12:30:00', 2),
(17, '2026-03-18 17:20:00', 2),
(1, '2026-03-18 17:21:00', 3),
(18, '2026-03-18 17:20:00', 1),
(19, '2026-03-18 17:20:00', 2),

-- 2026-03-19
(1, '2026-03-19 09:00:00', 2),
(3, '2026-03-19 09:20:00', 2),
(5, '2026-03-19 10:10:00', 5),
(9, '2026-03-19 11:15:00', 3),
(16, '2026-03-19 13:00:00', 2),
(20, '2026-03-19 18:00:00', 1),

-- 2026-03-20
(1, '2026-03-20 08:50:00', 3),
(3, '2026-03-20 09:15:00', 3),
(5, '2026-03-20 09:50:00', 7),
(8, '2026-03-20 10:30:00', 5),
(10, '2026-03-20 11:10:00', 4),
(11, '2026-03-20 12:00:00', 3),
(15, '2026-03-20 13:15:00', 3),
(17, '2026-03-20 17:45:00', 2),

-- 2026-03-21
(3, '2026-03-21 09:05:00', 2),
(5, '2026-03-21 09:40:00', 6),
(8, '2026-03-21 10:20:00', 4),
(9, '2026-03-21 11:00:00', 3),
(10, '2026-03-21 11:35:00', 4),
(16, '2026-03-21 13:20:00', 3),
(20, '2026-03-21 17:30:00', 2),

-- 2026-03-22
(1, '2026-03-22 09:25:00', 1),
(3, '2026-03-22 10:00:00', 2),
(5, '2026-03-22 10:40:00', 4),
(10, '2026-03-22 11:30:00', 2),
(15, '2026-03-22 13:00:00', 2),

-- 2026-03-23
(3, '2026-03-23 09:10:00', 2),
(5, '2026-03-23 09:50:00', 5),
(8, '2026-03-23 10:40:00', 3),
(11, '2026-03-23 11:20:00', 2),
(17, '2026-03-23 16:30:00', 2),

-- 2026-03-24
(1, '2026-03-24 08:55:00', 2),
(3, '2026-03-24 09:30:00', 2),
(5, '2026-03-24 10:05:00', 5),
(9, '2026-03-24 10:50:00', 3),
(10, '2026-03-24 11:40:00', 3),
(16, '2026-03-24 13:10:00', 2),
(6, '2026-03-24 10:10:00', 10),
(7, '2026-03-24 10:10:00', 20),
(2, '2026-03-24 10:10:00', 2),
(4, '2026-03-24 13:10:00', 10),

-- 2026-03-25
(3, '2026-03-25 09:15:00', 2),
(5, '2026-03-25 09:45:00', 4),
(8, '2026-03-25 10:30:00', 3),
(15, '2026-03-25 12:10:00', 2),
(20, '2026-03-25 17:40:00', 1),
(2, '2026-03-25 11:40:00', 10),
(1, '2026-03-25 11:40:00', 7),
(4, '2026-03-25 17:40:00', 3),

-- 2026-03-26
(1, '2026-03-26 09:00:00', 2),
(3, '2026-03-26 09:25:00', 3),
(5, '2026-03-26 10:00:00', 6),
(10, '2026-03-26 10:50:00', 3),
(16, '2026-03-26 12:20:00', 3),
(17, '2026-03-26 17:10:00', 2),
(2, '2026-03-26 11:10:00', 4),
(17, '2026-03-26 11:10:00', 8),
(14, '2026-03-26 11:10:00', 1),
(15, '2026-03-26 11:10:00', 3),
(12, '2026-03-26 11:10:00', 9),
(19, '2026-03-26 17:10:00', 2),
(20, '2026-03-26 17:10:00', 7),

-- 2026-03-27
(1, '2026-03-27 08:45:00', 3),
(3, '2026-03-27 09:10:00', 3),
(5, '2026-03-27 09:45:00', 7),
(8, '2026-03-27 10:25:00', 4),
(10, '2026-03-27 11:00:00', 4),
(15, '2026-03-27 12:30:00', 3),
(17, '2026-03-27 17:00:00', 2),
(2, '2026-03-27 17:00:00', 7),
(4, '2026-03-27 17:00:00', 10),
(6, '2026-03-27 17:00:00', 5),
(7, '2026-03-27 17:00:00', 9),
(9, '2026-03-27 17:00:00', 4),
(11, '2026-03-27 17:00:00', 10),
(12, '2026-03-27 17:00:00', 20),
(13, '2026-03-27 17:00:00', 23),

-- 2026-03-28
(1, '2026-03-28 08:40:00', 3),
(3, '2026-03-28 09:05:00', 3),
(5, '2026-03-28 09:40:00', 8),
(8, '2026-03-28 10:20:00', 5),
(9, '2026-03-28 11:00:00', 4),
(10, '2026-03-28 11:35:00', 4),
(16, '2026-03-28 13:10:00', 3),
(20, '2026-03-28 17:20:00', 2),
(2, '2026-03-28 17:20:00', 7),
(4, '2026-03-28 17:20:00', 4),
(6, '2026-03-28 17:20:00', 10),
(7, '2026-03-28 17:20:00', 17),
(11, '2026-03-28 17:20:00', 15),
(12, '2026-03-28 17:20:00', 8),
(13, '2026-03-28 17:20:00', 10),
(14, '2026-03-28 17:20:00', 2),
(15, '2026-03-28 17:20:00', 4),
(17, '2026-03-28 17:20:00', 7);

INSERT INTO inventory (product_id, date, opening_stock, stock_left)
WITH dates AS (
    SELECT '2026-03-18' AS dt UNION ALL
    SELECT '2026-03-19' UNION ALL
    SELECT '2026-03-20' UNION ALL
    SELECT '2026-03-21' UNION ALL
    SELECT '2026-03-22' UNION ALL
    SELECT '2026-03-23' UNION ALL
    SELECT '2026-03-24' UNION ALL
    SELECT '2026-03-25' UNION ALL
    SELECT '2026-03-26' UNION ALL
    SELECT '2026-03-27' UNION ALL
    SELECT '2026-03-28'
),
daily_sales AS (
    SELECT
        product_id,
        date(date_time) AS sale_date,
        SUM(stock_purchased) AS qty_sold
    FROM sales
    WHERE date(date_time) BETWEEN '2026-03-18' AND '2026-03-28'
    GROUP BY product_id, date(date_time)
)
SELECT
    p.product_id,
    d.dt,
    p.current_stock + COALESCE((
        SELECT SUM(ds.qty_sold)
        FROM daily_sales ds
        WHERE ds.product_id = p.product_id
          AND ds.sale_date >= d.dt
          AND ds.sale_date <= '2026-03-28'
    ), 0) AS opening_stock,
    p.current_stock + COALESCE((
        SELECT SUM(ds.qty_sold)
        FROM daily_sales ds
        WHERE ds.product_id = p.product_id
          AND ds.sale_date > d.dt
          AND ds.sale_date <= '2026-03-28'
    ), 0) AS stock_left
FROM products p
CROSS JOIN dates d
ORDER BY p.product_id, d.dt;
