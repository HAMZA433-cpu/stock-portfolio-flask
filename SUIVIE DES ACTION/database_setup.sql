-- Run this script in phpMyAdmin or MySQL command line
-- to manually create the database and tables

-- Create database
CREATE DATABASE IF NOT EXISTS stock_portfolio;
USE stock_portfolio;

-- Create trades table
CREATE TABLE IF NOT EXISTS trades (
    id INT AUTO_INCREMENT PRIMARY KEY,
    date DATE NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    type ENUM('BUY', 'SELL') NOT NULL,
    quantity DECIMAL(15, 4) NOT NULL,
    price_per_unit DECIMAL(15, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol (symbol),
    INDEX idx_date (date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Create last_prices table
CREATE TABLE IF NOT EXISTS last_prices (
    symbol VARCHAR(20) PRIMARY KEY,
    last_price DECIMAL(15, 2) NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Insert sample data (optional)
INSERT INTO trades (date, symbol, type, quantity, price_per_unit) VALUES
('2024-01-15', 'AAPL', 'BUY', 100, 150.50),
('2024-01-20', 'AAPL', 'BUY', 50, 155.75),
('2024-02-01', 'MSFT', 'BUY', 75, 380.25),
('2024-02-15', 'GOOGL', 'BUY', 30, 140.60),
('2024-03-01', 'AAPL', 'SELL', 25, 160.00);

-- Insert sample last prices (optional)
INSERT INTO last_prices (symbol, last_price) VALUES
('AAPL', 165.50),
('MSFT', 395.75),
('GOOGL', 145.20)
ON DUPLICATE KEY UPDATE last_price = VALUES(last_price);

-- Verify tables were created
SHOW TABLES;

-- Check trades data
SELECT * FROM trades;

-- Check last_prices data
SELECT * FROM last_prices;
