-- Lab 7 – Boolean-Based Blind SQL Injection (Level 2)
-- Purpose: infer data via TRUE / FALSE only

CREATE DATABASE IF NOT EXISTS xml_db;
USE xml_db;

DROP TABLE IF EXISTS credentials;

CREATE TABLE credentials (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100),
    secret VARCHAR(200)
);

INSERT INTO credentials (username, secret) VALUES
('admin', 'FLAG{L2_BOOLEAN_BLIND}');

GRANT ALL PRIVILEGES ON xml_db.* TO 'webapp'@'%';
FLUSH PRIVILEGES;
