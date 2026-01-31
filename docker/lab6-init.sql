-- Lab 6 – Database Enumeration (Level 2)
-- Purpose: enumerate table and columns of a classic users table

CREATE DATABASE IF NOT EXISTS profiles_db;
USE profiles_db;

DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS lab_flags;

CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100),
    password VARCHAR(100),
    email VARCHAR(150)
);

INSERT INTO users (username, password, email) VALUES
('alice', 'alice123', 'alice@mail.com'),
('bob', 'bob123', 'bob@mail.com'),
('admin', 'rootpass', 'admin@mail.com');

CREATE TABLE lab_flags (
    id INT PRIMARY KEY AUTO_INCREMENT,
    lab INT,
    flag_value VARCHAR(100)
);

INSERT INTO lab_flags (lab, flag_value) VALUES
(6, 'FLAG{L2_ENUM_DB}');

GRANT ALL PRIVILEGES ON profiles_db.* TO 'webapp'@'%';
FLUSH PRIVILEGES;
