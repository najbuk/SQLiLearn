-- Lab 2 – Tautology-Based SQL Injection (Level 1)
-- Purpose: OR 1=1 logic, login as admin

CREATE DATABASE IF NOT EXISTS products_db;
USE products_db;

DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS lab_flags;

CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100),
    password VARCHAR(100),
    role VARCHAR(50)
);

INSERT INTO users (username, password, role) VALUES
('guest', 'guest123', 'user'),
('admin', 'supersecret', 'admin');

-- Simple products table for tautology / UNION-style attacks
CREATE TABLE products (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100),
    description VARCHAR(255)
);

INSERT INTO products (name, description) VALUES
('Laptop', 'Standard developer laptop'),
('Web Security Handbook', 'Book about SQL injection and web security'),
('VPN Subscription', 'Secure remote access service');

CREATE TABLE lab_flags (
    id INT PRIMARY KEY AUTO_INCREMENT,
    lab INT,
    flag_value VARCHAR(100)
);

INSERT INTO lab_flags (lab, flag_value) VALUES
(2, 'FLAG{L1_TAUTOLOGY_SQLI}');

GRANT ALL PRIVILEGES ON products_db.* TO 'webapp'@'%';
FLUSH PRIVILEGES;
