-- Lab 1 – Basic SQL Injection Login (Level 1)
-- Purpose: basic login bypass with unsanitized username/password

CREATE DATABASE IF NOT EXISTS login_db;
USE login_db;

DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS lab_flags;

CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100),
    password VARCHAR(100)
);

INSERT INTO users (username, password) VALUES
('user', 'user123'),
('admin', 'admin123');

CREATE TABLE lab_flags (
    id INT PRIMARY KEY AUTO_INCREMENT,
    lab INT,
    flag_value VARCHAR(100)
);

INSERT INTO lab_flags (lab, flag_value) VALUES
(1, 'FLAG{L1_BASIC_LOGIN_BYPASS}');

GRANT ALL PRIVILEGES ON login_db.* TO 'webapp'@'%';
FLUSH PRIVILEGES;
