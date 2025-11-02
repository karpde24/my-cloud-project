CREATE DATABASE IF NOT EXISTS mydb CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE mydb;

CREATE TABLE IF NOT EXISTS notes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(120) NOT NULL,
  body TEXT NOT NULL
);

INSERT INTO notes (title, body)
VALUES ('Hello', 'This is a sample note')
ON DUPLICATE KEY UPDATE title=VALUES(title);
