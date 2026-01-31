
-- Lab 4 – Finding Vulnerable Input (Level 1)
-- Purpose: only one input field is injectable

CREATE DATABASE IF NOT EXISTS users_db;
USE users_db;

DROP TABLE IF EXISTS accounts;
DROP TABLE IF EXISTS lab_flags;

CREATE TABLE accounts (
    id INT PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(150),
    password VARCHAR(100)
);

INSERT INTO accounts (email, password) VALUES
('test@example.com', 'test123'),
('admin@example.com', 'adminpass');

CREATE TABLE lab_flags (
    id INT PRIMARY KEY AUTO_INCREMENT,
    lab INT,
    flag_value VARCHAR(100)
);

INSERT INTO lab_flags (lab, flag_value) VALUES
(4, 'FLAG{L1_FIND_INPUT}');

GRANT ALL PRIVILEGES ON users_db.* TO 'webapp'@'%';
FLUSH PRIVILEGES;
