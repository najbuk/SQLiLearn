
-- Lab 3 – Error-Based SQL Injection (Level 1)
-- Purpose: trigger SQL errors and leak info

CREATE DATABASE IF NOT EXISTS store_db;
USE store_db;

DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS error_secrets;
DROP TABLE IF EXISTS orders;

CREATE TABLE products (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100),
    price DECIMAL(10,2)
);

INSERT INTO products (name, price) VALUES
('Laptop', 3500),
('Phone', 2500),
('Tablet', 1800);

-- Compatibility table so existing lab code that queries "orders"
-- still works; mirrors the products data.
CREATE TABLE orders (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100),
    price DECIMAL(10,2)
);

INSERT INTO orders (name, price)
SELECT name, price FROM products;

-- Hidden table that can be extracted via error-based SQLi
CREATE TABLE error_secrets (
    id INT PRIMARY KEY AUTO_INCREMENT,
    secret_key VARCHAR(100),
    secret_value VARCHAR(200)
);

INSERT INTO error_secrets (secret_key, secret_value) VALUES
('flag', 'FLAG{L1_ERROR_BASED_SQLI}');

GRANT ALL PRIVILEGES ON store_db.* TO 'webapp'@'%';
FLUSH PRIVILEGES;
-- Create payment_methods table
