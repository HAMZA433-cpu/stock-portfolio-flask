# 🚀 Quick Start Guide - Stock Portfolio Manager

## ⚠️ IMPORTANT: MySQL Setup for XAMPP

Before running the application, you need to ensure MySQL in XAMPP is properly configured.

### Step 1: Start XAMPP MySQL

1. Open **XAMPP Control Panel**
2. Click **Start** next to MySQL
3. Wait until it shows "Running" status (green background)

### Step 2: Configure MySQL User (If needed)

The error "Access denied for user 'root'@'localhost'" means MySQL authentication needs setup.

**Option A: Use phpMyAdmin (Recommended)**
1. In XAMPP Control Panel, click **Admin** next to MySQL (opens phpMyAdmin)
2. Go to **User accounts** tab
3. Find user **root** with Host **localhost**
4. Click **Edit privileges**
5. Click **Change password**
6. Select "No password" OR set a password
7. Click **Go** to save

**Option B: Reset MySQL Password via Command Line**
```bash
# Navigate to XAMPP MySQL bin folder
cd C:\xampp\mysql\bin

# Login to MySQL (press Enter when asked for password if none set)
mysql.exe -u root -p

# In MySQL console, run:
ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '';
FLUSH PRIVILEGES;
EXIT;
```

### Step 3: Update config.py

If you set a password, update `config.py`:
```python
DB_PASSWORD = 'your_password_here'  # Replace with your actual password
```

If no password (default XAMPP):
```python
DB_PASSWORD = ''  # Empty string
```

### Step 4: Run Database Setup

```bash
python setup_db.py
```

This will:
- ✅ Test MySQL connection
- ✅ Create the `stock_portfolio` database
- ✅ Create required tables (`trades`, `last_prices`)
- ✅ Optionally insert sample data

### Step 5: Run the Application

```bash
python app.py
```

Visit: **http://127.0.0.1:5000**

---

## 🔧 Troubleshooting

### Error: "Access denied for user 'root'@'localhost'"

**Solutions:**
1. Make sure MySQL is running in XAMPP Control Panel
2. Check if you have a password set for root user
3. Try resetting MySQL password (see Option B above)
4. Verify `config.py` has correct credentials

### Error: "Can't connect to MySQL server on 'localhost'"

**Solutions:**
1. Start MySQL from XAMPP Control Panel
2. Check if port 3306 is blocked by firewall
3. Check if another MySQL service is using port 3306

### Error: "Database 'stock_portfolio' doesn't exist"

**Solution:**
- Run `python setup_db.py` to create the database

---

## 📊 Application Features

### 1. Portfolio Dashboard (`/`)
- View all positions aggregated by symbol
- See total quantity, average cost, last price
- Calculate P&L latent in real-time
- Update last price per symbol (inline)

### 2. Add Trade (`/trade/new`)
- Create new BUY or SELL operations
- Fields: Date, Symbol, Type, Quantity, Price
- Automatic validation (qty > 0, price > 0)

### 3. All Trades (`/trades`)
- List all historical trades
- Delete trades with confirmation
- See total value per trade

---

## 💡 Usage Examples

### Example Workflow:

1. **Add a BUY trade**
   - Symbol: AAPL
   - Type: BUY
   - Quantity: 100
   - Price: 150.50 MAD

2. **Add another BUY**
   - Symbol: AAPL
   - Type: BUY
   - Quantity: 50
   - Price: 155.00 MAD

3. **Update last price**
   - Go to Portfolio (/)
   - Click "Update Price" for AAPL
   - Enter: 160.00 MAD
   - See P&L calculated automatically!

4. **Add a SELL**
   - Symbol: AAPL
   - Type: SELL
   - Quantity: 25
   - Price: 160.00 MAD

**Result:** Portfolio shows 125 shares of AAPL with weighted average cost and P&L

---

## 🧮 Calculation Logic

### Total Quantity
```
Σ(qty BUY) − Σ(qty SELL)
```

### Average Cost (Weighted)
```
Σ(qty × price) / Σ(qty) [only for BUY trades]
```

### P&L Latent
```
(Last Price − Average Cost) × Total Quantity
```
*Only calculated if last price is provided*

---

## 📁 Project Structure

```
SUIVIE DES ACTION/
├── app.py                 # Main Flask application
├── config.py              # Database configuration
├── setup_db.py            # Database setup script
├── requirements.txt       # Python dependencies
├── templates/
│   ├── base.html         # Base template with navbar
│   ├── index.html        # Portfolio dashboard
│   ├── new_trade.html    # Add trade form
│   └── trades.html       # All trades list
├── SETUP.md              # Detailed setup guide
└── QUICK_START.md        # This file
```

---

## 🎯 Educational Objectives Achieved

✅ MySQL database integration with Flask  
✅ Complete CRUD operations (Create, Read, Update, Delete)  
✅ Financial calculations (avg cost, P&L, position size)  
✅ Form validation (quantities and prices > 0)  
✅ SaaS structure (routes, templates, database)  
✅ **BONUS:** Editable last price per symbol  

---

## 📞 Need Help?

Common issues and solutions are in the Troubleshooting section above.

For XAMPP MySQL issues specifically:
1. Check XAMPP error logs: `C:\xampp\mysql\data\mysql_error.log`
2. Verify MySQL is listening on port 3306
3. Try restarting XAMPP MySQL service

**Happy Trading! 📈**
