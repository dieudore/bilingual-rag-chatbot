CREATE DATABASE IF NOT EXISTS rag_chatbot_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE rag_chatbot_db;

CREATE TABLE IF NOT EXISTS chat_sessions (
    session_id VARCHAR(64) PRIMARY KEY,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    title VARCHAR(255) DEFAULT 'New Conversation'
);

CREATE TABLE IF NOT EXISTS chat_messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    session_id VARCHAR(64) NOT NULL,
    role ENUM('user', 'assistant') NOT NULL,
    language VARCHAR(10) NOT NULL,
    content TEXT NOT NULL,
    sources TEXT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES chat_sessions(session_id) ON DELETE CASCADE