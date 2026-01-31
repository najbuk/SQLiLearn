
-- Lab 5 – UNION-Based SQL Injection (Level 2)
-- Purpose: use UNION SELECT to read hidden data

CREATE DATABASE IF NOT EXISTS accounts_db;
USE accounts_db;

DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS secrets;

CREATE TABLE products (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100),
    price DECIMAL(10,2)
);

CREATE TABLE secrets (
    id INT PRIMARY KEY AUTO_INCREMENT,
    secret_data VARCHAR(200)
);

INSERT INTO products (name, price) VALUES
('Monitor', 800),
('Keyboard', 200);

INSERT INTO secrets (secret_data) VALUES
('FLAG{L2_UNION_SQLI}');

GRANT ALL PRIVILEGES ON accounts_db.* TO 'webapp'@'%';
FLUSH PRIVILEGES;
