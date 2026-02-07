INSERT INTO books (isbn, title, author, price, stock) VALUES
('9780132350884', 'Clean Code', 'Robert C. Martin', 30.0, 10),
('9780201616224', 'The Pragmatic Programmer', 'Andrew Hunt', 25.0, 5),
('9781491950357', 'Fluent Python', 'Luciano Ramalho', 40.0, 8),
('9780596007126', 'Head First Design Patterns', 'Eric Freeman', 35.0, 7),
('9780131103627', 'The C Programming Language', 'Brian W. Kernighan', 20.0, 12),
('9780321751041', 'Effective Java', 'Joshua Bloch', 45.0, 6),
('9781492078005', 'Python Crash Course', 'Eric Matthes', 28.0, 9),
('9780134685991', 'Java Concurrency in Practice', 'Brian Goetz', 50.0, 4),
('9780596517748', 'JavaScript: The Good Parts', 'Douglas Crockford', 22.0, 11),
('9781492037255', 'Data Science from Scratch', 'Joel Grus', 38.0, 5);

INSERT INTO customers (name, email) VALUES
('Customer'   , 'Ahmad@gmail.com'),
('Customer', 'Mohammad@gmail.com'),
('Customer'    , 'Malk@gmail.com'),
('Customer'    , 'Ayah@gmail.com'),
('Customer'   , 'Moath@gmail.com'),
('Customer'   , 'Areej@gmail.com');

INSERT INTO orders (customer_id) VALUES
(1),
(2),
(3),
(4);

INSERT INTO order_items (order_id, isbn, quantity) VALUES
(1, '9780132350884', 2),
(1, '9780201616224', 1),
(2, '9781491950357', 1),
(2, '9780596007126', 2),
(3, '9780131103627', 1),
(3, '9780321751041', 1),
(4, '9781492078005', 3),
(4, '9780134685991', 1);
