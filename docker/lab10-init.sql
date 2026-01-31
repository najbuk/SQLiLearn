-- Lab 10 – SQL Injection Prevention (SECURE) (Level 3)
-- Purpose: demonstrate parameterized queries where SQLi fails

CREATE DATABASE IF NOT EXISTS system_db;
USE system_db;

DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS lab_flags;

CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100),
    password VARCHAR(200)
);

INSERT INTO users (username, password) VALUES
('admin', 'securepassword');

CREATE TABLE lab_flags (
    id INT PRIMARY KEY AUTO_INCREMENT,
    lab INT,
    flag_value VARCHAR(100)
);

INSERT INTO lab_flags (lab, flag_value) VALUES
(10, 'FLAG{L3_PREVENTION}');

GRANT ALL PRIVILEGES ON system_db.* TO 'webapp'@'%';
FLUSH PRIVILEGES;
