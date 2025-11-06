# 📈 Stock Portfolio Manager - Setup Guide

## Prerequisites
- XAMPP installed with MySQL running
- Python 3.8 or higher

## Installation Steps

### 1. Start XAMPP MySQL
- Open XAMPP Control Panel
- Start Apache (optional, for phpMyAdmin)
- Start MySQL

### 2. Install Python Dependencies
Open terminal in this directory and run:
```bash
pip install -r requirements.txt
```

### 3. Run the Application
```bash
python app.py
```

The database and tables will be created automatically on first run.

### 4. Access the Application
Open your browser and navigate to:
```
http://127.0.0.1:5000
```

## Features

### ✅ Complete CRUD Operations
- **Create**: Add new trades (BUY/SELL)
- **Read**: View portfolio positions and trade history
- **Update**: Update last prices for symbols (bonus feature)
- **Delete**: Remove trades

### 📊 Financial Calculations
1. **Total Quantity**: Σ(qty BUY) − Σ(qty SELL)
2. **Average Cost**: Σ(qty × price) / Σ(qty) for BUY trades
3. **P&L Latent**: (Last Price − Average Cost) × Total Quantity

### 🎯 Pages
- `/` - Portfolio positions aggregated by symbol
- `/trade/new` - Add new trade
- `/trades` - List all trades with delete option

## Database Schema

### trades table
- id (INT, AUTO_INCREMENT)
- date (DATE)
- symbol (VARCHAR)
- type (ENUM: BUY/SELL)
- quantity (DECIMAL)
- price_per_unit (DECIMAL)
- created_at (TIMESTAMP)

### last_prices table
- symbol (VARCHAR, PRIMARY KEY)
- last_price (DECIMAL)
- updated_at (TIMESTAMP)

## Usage Tips
1. Add trades using the "New Trade" page
2. Update last prices directly from the portfolio page
3. Monitor P&L in real-time as you update prices
4. Delete incorrect trades from the "All Trades" page

## Technologies
- Flask 3.0.0
- MySQL (via XAMPP)
- Bootstrap 5.3.0
- mysql-connector-python
