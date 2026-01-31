-- Lab 8 – Time-Based Blind SQL Injection (Level 2)
-- Purpose: use time delays to confirm injection

CREATE DATABASE IF NOT EXISTS nosql_db;
USE nosql_db;

DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100),
    password VARCHAR(200)
);

INSERT INTO users (username, password) VALUES
('admin', 'FLAG{L2_TIME_BLIND}');

GRANT ALL PRIVILEGES ON nosql_db.* TO 'webapp'@'%';
FLUSH PRIVILEGES;
