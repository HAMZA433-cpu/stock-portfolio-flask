# 🔧 MySQL Connection Troubleshooting Guide

## The Issue
You're seeing: **"Access denied for user 'root'@'localhost' (using password: NO)"**

This means MySQL is running but refusing the connection.

---

## ✅ SOLUTION 1: Use phpMyAdmin (Easiest)

### Step 1: Create Database via phpMyAdmin
1. **Open XAMPP Control Panel**
2. Start **MySQL** (if not running)
3. Click **Admin** button next to MySQL
4. This opens **phpMyAdmin** in your browser

### Step 2: Import Database
1. In phpMyAdmin, click **SQL** tab at the top
2. Open the file: `database_setup.sql` (in this folder)
3. Copy ALL the SQL code
4. Paste it into the SQL tab in phpMyAdmin
5. Click **Go**
6. Database and tables will be created!

### Step 3: Test the App
1. The Flask app is already running at http://127.0.0.1:5000
2. Click the preview button to open it
3. You should now see the portfolio page!

---

## ✅ SOLUTION 2: Fix MySQL Authentication

### Option A: Remove MySQL Password (Default XAMPP)
1. Open phpMyAdmin (XAMPP Control Panel → MySQL → Admin)
2. Click **User accounts** tab
3. Find user **root** with host **localhost**
4. Click **Edit privileges**
5. Click **Change password**
6. Select **"No password"**
7. Click **Go**

### Option B: Set a Password and Update config.py
1. In phpMyAdmin → User accounts
2. Click **Edit privileges** for root@localhost
3. Click **Change password**
4. Set password to: `root` (or anything you want)
5. Click **Go**
6. **Update config.py**:
```python
DB_PASSWORD = 'root'  # Use the password you just set
```

---

## ✅ SOLUTION 3: Command Line Method

### For Windows with XAMPP:

1. **Open Command Prompt as Administrator**

2. **Navigate to XAMPP MySQL bin folder:**
```cmd
cd C:\xampp\mysql\bin
```

3. **Login to MySQL:**
```cmd
mysql.exe -u root
```
(Press Enter when asked for password)

4. **Reset password to empty:**
```sql
ALTER USER 'root'@'localhost' IDENTIFIED BY '';
FLUSH PRIVILEGES;
EXIT;
```

5. **Verify config.py has:**
```python
DB_PASSWORD = ''
```

---

## ✅ SOLUTION 4: Alternative - Use SQLite Instead

If MySQL continues to give issues, you can quickly switch to SQLite:

1. Update `requirements.txt`:
```
Flask==3.0.0
```
(Remove mysql-connector-python)

2. I can help you convert the app to use SQLite instead

---

## 🎯 Quick Test Checklist

Before running the app, verify:

- [ ] XAMPP MySQL is **running** (green in Control Panel)
- [ ] Port 3306 is **open** (not blocked by firewall)
- [ ] Database `stock_portfolio` **exists** (check in phpMyAdmin)
- [ ] Tables `trades` and `last_prices` **exist**
- [ ] `config.py` has correct **password** (empty `''` or your password)

---

## 🚀 Once MySQL is Connected

The app will automatically:
1. ✅ Create database and tables on first run
2. ✅ Start Flask server on http://127.0.0.1:5000
3. ✅ Allow you to add trades and manage portfolio

---

## 📝 Next Steps After Fixing

1. **Click the preview button** to open the app in browser
2. **Add your first trade:**
   - Go to "New Trade"
   - Fill in the form (e.g., BUY 100 AAPL @ 150.00)
   - Submit
3. **Update last price:**
   - Go back to Portfolio
   - Click "Update Price" for your symbol
   - Enter current price
4. **See P&L calculated automatically!**

---

## 💡 Pro Tip

The **easiest way** is Solution 1 (phpMyAdmin):
- Just import the `database_setup.sql` file
- Everything will work immediately
- No password configuration needed

The app is **already running** - once MySQL is set up, just refresh the page!

---

## Need More Help?

Check these files in order:
1. `QUICK_START.md` - Setup instructions
2. `TROUBLESHOOTING.md` - This file
3. `ARCHITECTURE.md` - How the app works
4. `SETUP.md` - Detailed setup guide

**The Flask app is waiting for you at: http://127.0.0.1:5000** 🚀
