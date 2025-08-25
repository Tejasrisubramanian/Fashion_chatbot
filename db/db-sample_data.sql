--Users--
INSERT INTO Users(name,email,password,phone_number)
VALUES
('Kope Krissnan','KopeKrissnan.P@cybersecurity-nxxt.com','9865898943Kk',9865898943),
('Surya','Surya.C@cybersecurity-nxxt.com','8870752656S',8870752656),
('Teja Seri','TejaSri.S@cybersecurity-nxxt.com','6380903342Ts',6380903342),
('Asheatha Maris','Ashwatha.M@cybersecurity-nxxt.com','8667873081Am',8667873081),
('Thrisha','Thrisha.S@cybersecurity-nxxt.com','7904903123T',7904903123),
('Srinithy','Srinithy.A@cybersecurity-nxxt.com','9361815602Sn',9361815602);

--Products--
INSERT INTO Products (product_id, name, category, price, stock_qty, description, image_url, created_at, updated_at) VALUES
(gen_random_uuid(), 'Red T-Shirt', 'Clothing', 499.99, 50, 'Cotton red t-shirt', 'https://picsum.photos/200?random=1', now(), now()),
(gen_random_uuid(), 'Blue Jeans', 'Clothing', 1299.50, 30, 'Slim fit jeans', 'https://picsum.photos/200?random=2', now(), now()),
(gen_random_uuid(), 'Running Shoes', 'Footwear', 2499.00, 20, 'Lightweight running shoes', 'https://picsum.photos/200?random=3', now(), now()),
(gen_random_uuid(), 'Smart Watch', 'Electronics', 4999.00, 10, 'Fitness smartwatch', 'https://picsum.photos/200?random=4', now(), now()),
(gen_random_uuid(), 'Leather Jacket', 'Clothing', 3499.00, 15, 'Stylish leather jacket', 'https://picsum.photos/200?random=5', now(), now()),
(gen_random_uuid(), 'Sunglasses', 'Accessories', 799.00, 40, 'UV protected sunglasses', 'https://picsum.photos/200?random=6', now(), now()),
(gen_random_uuid(), 'Backpack', 'Accessories', 1999.00, 25, 'Durable travel backpack', 'https://picsum.photos/200?random=7', now(), now()),
(gen_random_uuid(), 'Wireless Earbuds', 'Electronics', 2999.00, 35, 'Bluetooth earbuds', 'https://picsum.photos/200?random=8', now(), now()),
(gen_random_uuid(), 'Formal Shoes', 'Footwear', 2199.00, 12, 'Leather formal shoes', 'https://picsum.photos/200?random=9', now(), now()),
(gen_random_uuid(), 'Sports Cap', 'Accessories', 299.00, 60, 'Cotton sports cap', 'https://picsum.photos/200?random=10', now(), now());

--Orders--
INSERT INTO Orders (order_id, user_id, total_amount, status, created_at) VALUES
(gen_random_uuid(), (SELECT user_id FROM Users LIMIT 1), 1799.49, 'PENDING', now()),
(gen_random_uuid(), (SELECT user_id FROM Users OFFSET 1 LIMIT 1), 2499.00, 'SHIPPED', now()),
(gen_random_uuid(), (SELECT user_id FROM Users OFFSET 2 LIMIT 1), 4999.00, 'DELIVERED', now()),
(gen_random_uuid(), (SELECT user_id FROM Users OFFSET 3 LIMIT 1), 1299.00, 'PENDING', now()),
(gen_random_uuid(), (SELECT user_id FROM Users OFFSET 4 LIMIT 1), 3499.00, 'DELIVERED', now()),
(gen_random_uuid(), (SELECT user_id FROM Users OFFSET 5 LIMIT 1), 799.00, 'PENDING', now());


--Order Items--
INSERT INTO Order_Items (order_item_id, order_id, product_id, quantity, unit_price) VALUES
(gen_random_uuid(), (SELECT order_id FROM Orders LIMIT 1), (SELECT product_id FROM Products LIMIT 1), 2, 499.99),
(gen_random_uuid(), (SELECT order_id FROM Orders OFFSET 1 LIMIT 1), (SELECT product_id FROM Products OFFSET 1 LIMIT 1), 1, 1299.50),
(gen_random_uuid(), (SELECT order_id FROM Orders OFFSET 2 LIMIT 1), (SELECT product_id FROM Products OFFSET 2 LIMIT 1), 1, 2499.00),
(gen_random_uuid(), (SELECT order_id FROM Orders OFFSET 3 LIMIT 1), (SELECT product_id FROM Products OFFSET 3 LIMIT 1), 1, 4999.00),
(gen_random_uuid(), (SELECT order_id FROM Orders OFFSET 4 LIMIT 1), (SELECT product_id FROM Products OFFSET 4 LIMIT 1), 1, 3499.00),
(gen_random_uuid(), (SELECT order_id FROM Orders OFFSET 5 LIMIT 1), (SELECT product_id FROM Products OFFSET 5 LIMIT 1), 1, 799.00);


--User Preferences--
INSERT INTO User_Preferences (preference_id, user_id, style_preferences, size, color_preferences) VALUES
(gen_random_uuid(), (SELECT user_id FROM Users LIMIT 1), 'Casual Wear', 'M', 'Red, Blue'),
(gen_random_uuid(), (SELECT user_id FROM Users OFFSET 1 LIMIT 1), 'Sportswear', 'L', 'Black, White'),
(gen_random_uuid(), (SELECT user_id FROM Users OFFSET 2 LIMIT 1), 'Formal Wear', 'M', 'Blue, Grey'),
(gen_random_uuid(), (SELECT user_id FROM Users OFFSET 3 LIMIT 1), 'Party Wear', 'S', 'Red, Gold'),
(gen_random_uuid(), (SELECT user_id FROM Users OFFSET 4 LIMIT 1), 'Streetwear', 'XL', 'Black, Green'),
(gen_random_uuid(), (SELECT user_id FROM Users OFFSET 5 LIMIT 1), 'Ethnic Wear', 'L', 'Yellow, White');


--Chat Logs--
INSERT INTO Chat_Logs (log_id, user_id, message, sender, timestamp) VALUES
(gen_random_uuid(), (SELECT user_id FROM Users LIMIT 1), 'Hello, I need help with my order.', 'user', now()),
(gen_random_uuid(), (SELECT user_id FROM Users OFFSET 1 LIMIT 1), 'Sure, I can assist you with that.', 'bot', now()),
(gen_random_uuid(), (SELECT user_id FROM Users OFFSET 2 LIMIT 1), 'Do you have discounts on sneakers?', 'user', now()),
(gen_random_uuid(), (SELECT user_id FROM Users OFFSET 3 LIMIT 1), 'Yes, 20% off this week.', 'bot', now()),
(gen_random_uuid(), (SELECT user_id FROM Users OFFSET 4 LIMIT 1), 'I want to buy a jacket.', 'user', now()),
(gen_random_uuid(), (SELECT user_id FROM Users OFFSET 5 LIMIT 1), 'Jacket added to your cart.', 'bot', now());
