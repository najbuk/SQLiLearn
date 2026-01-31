
-- Lab 9 – Logic / Stored Procedure SQL Injection (Level 3)
-- Purpose: manipulate business logic (approval flag)

CREATE DATABASE IF NOT EXISTS advanced_db;
USE advanced_db;

DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS lab_flags;

CREATE TABLE orders (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user VARCHAR(100),
    amount DECIMAL(10,2),
    approved TINYINT(1)
);

INSERT INTO orders (user, amount, approved) VALUES
('user', 100.00, 0),
('admin', 9999.99, 1);

CREATE TABLE lab_flags (
    id INT PRIMARY KEY AUTO_INCREMENT,
    lab INT,
    flag_value VARCHAR(100)
);

INSERT INTO lab_flags (lab, flag_value) VALUES
(9, 'FLAG{L3_LOGIC_SQLI}');

GRANT ALL PRIVILEGES ON advanced_db.* TO 'webapp'@'%';
FLUSH PRIVILEGES;
