# 📊 Application Architecture & Flow

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    USER BROWSER                         │
│              http://127.0.0.1:5000                      │
└────────────────┬────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────┐
│                  FLASK APPLICATION                      │
│  ┌─────────────────────────────────────────────────┐   │
│  │  Routes (app.py)                                │   │
│  │  • GET  /           → Portfolio Dashboard       │   │
│  │  • GET  /trade/new  → Add Trade Form           │   │
│  │  • POST /trade/new  → Create Trade             │   │
│  │  • GET  /trades     → List All Trades          │   │
│  │  • POST /trade/delete/<id> → Delete Trade      │   │
│  │  • POST /update_price/<symbol> → Update Price  │   │
│  └─────────────────────────────────────────────────┘   │
│                         │                               │
│  ┌─────────────────────────────────────────────────┐   │
│  │  Business Logic                                 │   │
│  │  • calculate_positions()                        │   │
│  │  • get_db_connection()                          │   │
│  │  • init_db()                                    │   │
│  └─────────────────────────────────────────────────┘   │
│                         │                               │
│  ┌─────────────────────────────────────────────────┐   │
│  │  Templates (Jinja2)                             │   │
│  │  • base.html    → Base layout + navbar          │   │
│  │  • index.html   → Portfolio positions table     │   │
│  │  • new_trade.html → Trade form                  │   │
│  │  • trades.html  → Trade history list            │   │
│  └─────────────────────────────────────────────────┘   │
└────────────────┬────────────────────────────────────────┘
                 │
                 ▼
┌─────────────────────────────────────────────────────────┐
│              MYSQL DATABASE (XAMPP)                     │
│  ┌─────────────────────────────────────────────────┐   │
│  │  Database: stock_portfolio                      │   │
│  │                                                  │   │
│  │  Table: trades                                  │   │
│  │  • id (PK)                                      │   │
│  │  • date                                         │   │
│  │  • symbol                                       │   │
│  │  • type (BUY/SELL)                              │   │
│  │  • quantity                                     │   │
│  │  • price_per_unit                               │   │
│  │  • created_at                                   │   │
│  │                                                  │   │
│  │  Table: last_prices                             │   │
│  │  • symbol (PK)                                  │   │
│  │  • last_price                                   │   │
│  │  • updated_at                                   │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

## Data Flow Diagram

### 1. View Portfolio (/)
```
User → GET / → Flask
             ↓
       calculate_positions()
             ↓
       Query: SELECT DISTINCT symbol FROM trades
             ↓
       For each symbol:
         • Get all trades
         • Calculate total quantity (BUY - SELL)
         • Calculate weighted average cost
         • Get last price from last_prices table
         • Calculate P&L
             ↓
       Render index.html with positions
             ↓
       User sees portfolio table
```

### 2. Add Trade (POST /trade/new)
```
User fills form → POST /trade/new → Flask
                                    ↓
                              Validate inputs:
                              • quantity > 0
                              • price > 0
                              • symbol not empty
                                    ↓
                              INSERT INTO trades
                                    ↓
                              Redirect to /
                                    ↓
                              User sees updated portfolio
```

### 3. Update Last Price (POST /update_price/<symbol>)
```
User clicks "Update Price" → Modal opens
                                ↓
User enters price → POST /update_price/AAPL
                                ↓
                    INSERT INTO last_prices
                    ON DUPLICATE KEY UPDATE
                                ↓
                    Redirect to /
                                ↓
                    Portfolio recalculates P&L
```

### 4. Delete Trade (POST /trade/delete/<id>)
```
User clicks Delete → Confirmation modal
                            ↓
User confirms → POST /trade/delete/5
                            ↓
                DELETE FROM trades WHERE id = 5
                            ↓
                Redirect to /trades
                            ↓
                Trade removed from list
```

## Financial Calculations

### Weighted Average Cost Algorithm
```python
For symbol in symbols:
    total_qty = 0
    total_cost = 0
    buy_qty = 0
    
    For each trade:
        if trade.type == 'BUY':
            total_qty += trade.quantity
            total_cost += trade.quantity * trade.price
            buy_qty += trade.quantity
        else:  # SELL
            total_qty -= trade.quantity
    
    if buy_qty > 0:
        avg_cost = total_cost / buy_qty
    
    return avg_cost
```

### P&L Calculation
```python
if last_price and avg_cost and total_qty > 0:
    pnl = (last_price - avg_cost) * total_qty
```

### Example Calculation

**Trades:**
- BUY 100 @ 150.00 MAD
- BUY 50 @ 160.00 MAD  
- SELL 30 @ 165.00 MAD

**Calculation:**
```
Total Quantity = 100 + 50 - 30 = 120

Average Cost = (100 × 150 + 50 × 160) / (100 + 50)
             = (15000 + 8000) / 150
             = 23000 / 150
             = 153.33 MAD

Last Price = 170.00 MAD (user input)

P&L = (170.00 - 153.33) × 120
    = 16.67 × 120
    = 2000.40 MAD profit
```

## Security Considerations

### Implemented
✅ CSRF protection via Flask's secret_key
✅ SQL injection protection (parameterized queries)
✅ Input validation (server-side)
✅ Type enforcement (ENUM for BUY/SELL)

### Production Recommendations
- Change `app.secret_key` to a strong random value
- Set MySQL password for root user
- Use environment variables for sensitive config
- Enable HTTPS
- Add user authentication
- Implement rate limiting

## Database Schema Details

### trades table
```sql
CREATE TABLE trades (
    id INT AUTO_INCREMENT PRIMARY KEY,
    date DATE NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    type ENUM('BUY', 'SELL') NOT NULL,
    quantity DECIMAL(15, 4) NOT NULL,
    price_per_unit DECIMAL(15, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_symbol (symbol),
    INDEX idx_date (date)
);
```

### last_prices table
```sql
CREATE TABLE last_prices (
    symbol VARCHAR(20) PRIMARY KEY,
    last_price DECIMAL(15, 2) NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP 
                         ON UPDATE CURRENT_TIMESTAMP
);
```

## Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Backend Framework | Flask | 3.0.0 |
| Database | MySQL | 8.x (XAMPP) |
| Database Driver | mysql-connector-python | 8.2.0 |
| Template Engine | Jinja2 | 3.1.2 |
| Frontend Framework | Bootstrap | 5.3.0 |
| Python | Python | 3.8+ |

## File Structure

```
SUIVIE DES ACTION/
│
├── app.py                    # Main Flask application
│   ├── Routes                # URL endpoints
│   ├── Business Logic        # Calculation functions
│   └── Database Layer        # MySQL connections
│
├── config.py                 # Database configuration
│
├── setup_db.py              # Database initialization script
│
├── requirements.txt         # Python dependencies
│
├── templates/               # HTML templates
│   ├── base.html           # Base layout
│   ├── index.html          # Portfolio dashboard
│   ├── new_trade.html      # Add trade form
│   └── trades.html         # Trade history
│
├── start.bat               # Quick launcher (Windows)
├── setup.bat               # Setup script (Windows)
│
├── QUICK_START.md          # Quick setup guide
├── SETUP.md                # Detailed setup
└── ARCHITECTURE.md         # This file
```

## Extension Ideas

### Easy Extensions
1. Export portfolio to CSV
2. Add date range filter for trades
3. Show total portfolio value
4. Add currency selector (MAD, USD, EUR)
5. Trade notes/comments field

### Medium Extensions
1. Multi-user support with authentication
2. Real-time price updates (API integration)
3. Charts and graphs (Chart.js)
4. Email notifications for price alerts
5. Transaction import from CSV

### Advanced Extensions
1. Tax calculation (capital gains)
2. Dividend tracking
3. Portfolio performance analytics
4. Risk metrics (Sharpe ratio, volatility)
5. Mobile app (React Native)

---

**Built for educational purposes - MVP Stock Portfolio Manager** 🎓
