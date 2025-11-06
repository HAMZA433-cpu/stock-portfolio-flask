from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from mysql.connector import Error
from datetime import datetime
from decimal import Decimal
import re
import hashlib

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'

# Database configuration
# Database configuration
DB_CONFIG = {
    'host': '127.0.0.1',  # <-- LA CORRECTION EST ICI
    'port': 3307,
    'user': 'root',
    'password': '',
    'database': 'stock_portfolio'
}

def get_db_connection():
    """Create and return a database connection."""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def init_db():
    """Initialize the database and create tables if they don't exist."""
    try:
        # First connect without database to create it
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            port=DB_CONFIG['port'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password']
        )
        cursor = connection.cursor()
        
        # Create database if not exists
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        cursor.execute(f"USE {DB_CONFIG['database']}")
        
        # Create trades table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trades (
                id INT AUTO_INCREMENT PRIMARY KEY,
                date DATE NOT NULL,
                symbol VARCHAR(20) NOT NULL,
                type ENUM('BUY', 'SELL') NOT NULL,
                quantity DECIMAL(15, 4) NOT NULL,
                price_per_unit DECIMAL(15, 2) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create last_prices table for storing latest prices
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS last_prices (
                symbol VARCHAR(20) PRIMARY KEY,
                last_price DECIMAL(15, 2) NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        """)
        
        # Create users table for authentication
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        connection.commit()
        cursor.close()
        connection.close()
        print("Database initialized successfully!")
        
    except Error as e:
        print(f"Error initializing database: {e}")

def calculate_positions():
    """Calculate aggregated positions by symbol with financial metrics."""
    try:
        connection = get_db_connection()
        if not connection:
            print("No database connection available")
            return []
        
        cursor = connection.cursor(dictionary=True)
        
        # Get all unique symbols
        cursor.execute("SELECT DISTINCT symbol FROM trades ORDER BY symbol")
        symbols = [row['symbol'] for row in cursor.fetchall()]
        
        positions = []
        
        for symbol in symbols:
            # Get all trades for this symbol
            cursor.execute("""
                SELECT type, quantity, price_per_unit 
                FROM trades 
                WHERE symbol = %s 
                ORDER BY date
            """, (symbol,))
            trades = cursor.fetchall()
            
            total_qty = Decimal('0')
            total_cost = Decimal('0')
            buy_qty = Decimal('0')
            
            for trade in trades:
                qty = Decimal(str(trade['quantity']))
                price = Decimal(str(trade['price_per_unit']))
                
                if trade['type'] == 'BUY':
                    total_qty += qty
                    total_cost += qty * price
                    buy_qty += qty
                else:  # SELL
                    total_qty -= qty
            
            # Calculate average cost
            avg_cost = None
            if buy_qty > 0:
                avg_cost = total_cost / buy_qty
            
            # Get last price
            cursor.execute("SELECT last_price FROM last_prices WHERE symbol = %s", (symbol,))
            last_price_row = cursor.fetchone()
            last_price = Decimal(str(last_price_row['last_price'])) if last_price_row else None
            
            # Calculate P&L
            pnl = None
            if last_price and avg_cost and total_qty > 0:
                pnl = (last_price - avg_cost) * total_qty
            
            positions.append({
                'symbol': symbol,
                'total_quantity': total_qty,
                'average_cost': avg_cost,
                'last_price': last_price,
                'pnl': pnl
            })
        
        cursor.close()
        connection.close()
        return positions
        
    except Exception as e:
        print(f"Error in calculate_positions: {e}")
        return []

@app.route('/')
def index():
    """Display portfolio positions aggregated by symbol."""
    # Check if user is logged in
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        positions = calculate_positions()
    except Exception as e:
        print(f"Error calculating positions: {e}")
        positions = []
        flash('Unable to connect to database. Please check MySQL is running in XAMPP.', 'error')
    return render_template('index.html', positions=positions)

@app.route('/trade/new', methods=['GET', 'POST'])
def new_trade():
    """Add a new trade operation."""
    # Check if user is logged in
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        # Get form data
        date = request.form.get('date')
        symbol = request.form.get('symbol', '').strip().upper()
        trade_type = request.form.get('type')
        quantity = request.form.get('quantity')
        price_per_unit = request.form.get('price_per_unit')
        
        # Validation
        errors = []
        
        if not symbol:
            errors.append("Symbol cannot be empty")
        
        try:
            quantity = Decimal(quantity)
            if quantity <= 0:
                errors.append("Quantity must be greater than 0")
        except:
            errors.append("Invalid quantity")
        
        try:
            price_per_unit = Decimal(price_per_unit)
            if price_per_unit <= 0:
                errors.append("Price must be greater than 0")
        except:
            errors.append("Invalid price")
        
        if not date:
            errors.append("Date is required")
        
        if trade_type not in ['BUY', 'SELL']:
            errors.append("Invalid trade type")
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('new_trade.html')
        
        # Insert trade
        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            cursor.execute("""
                INSERT INTO trades (date, symbol, type, quantity, price_per_unit)
                VALUES (%s, %s, %s, %s, %s)
            """, (date, symbol, trade_type, quantity, price_per_unit))
            connection.commit()
            cursor.close()
            connection.close()
            
            flash(f'Trade added successfully: {trade_type} {quantity} {symbol} @ {price_per_unit} MAD', 'success')
            return redirect(url_for('index'))
        else:
            flash('Database connection error', 'error')
    
    return render_template('new_trade.html')

@app.route('/trades')
def list_trades():
    """List all trades with delete functionality."""
    # Check if user is logged in
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    connection = get_db_connection()
    if not connection:
        flash('Database connection error', 'error')
        return render_template('trades.html', trades=[])
    
    cursor = connection.cursor(dictionary=True)
    cursor.execute("""
        SELECT id, date, symbol, type, quantity, price_per_unit, created_at
        FROM trades
        ORDER BY date DESC, created_at DESC
    """)
    trades = cursor.fetchall()
    cursor.close()
    connection.close()
    
    return render_template('trades.html', trades=trades)

@app.route('/trade/delete/<int:trade_id>', methods=['POST'])
def delete_trade(trade_id):
    """Delete a trade by ID."""
    # Check if user is logged in
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM trades WHERE id = %s", (trade_id,))
        connection.commit()
        cursor.close()
        connection.close()
        flash('Trade deleted successfully', 'success')
    else:
        flash('Database connection error', 'error')
    
    return redirect(url_for('list_trades'))

@app.route('/update_price/<symbol>', methods=['POST'])
def update_last_price(symbol):
    """Update the last price for a symbol."""
    # Check if user is logged in
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    last_price = request.form.get('last_price')
    
    try:
        last_price = Decimal(last_price)
        if last_price <= 0:
            flash('Price must be greater than 0', 'error')
            return redirect(url_for('index'))
    except:
        flash('Invalid price', 'error')
        return redirect(url_for('index'))
    
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor()
        cursor.execute("""
            INSERT INTO last_prices (symbol, last_price)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE last_price = %s
        """, (symbol, last_price, last_price))
        connection.commit()
        cursor.close()
        connection.close()
        flash(f'Last price updated for {symbol}: {last_price} MAD', 'success')
    else:
        flash('Database connection error', 'error')
    
    return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page."""
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        
        errors = []
        
        # Email validation
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not email:
            errors.append("Email is required")
        elif not re.match(email_regex, email):
            errors.append("Invalid email format")
        
        # Password validation
        if not password:
            errors.append("Password is required")
        elif len(password) < 8:
            errors.append("Password must be at least 8 characters long")
        elif not re.search(r'[A-Z]', password):
            errors.append("Password must contain at least one uppercase letter")
        elif not re.search(r'[a-z]', password):
            errors.append("Password must contain at least one lowercase letter")
        elif not re.search(r'[0-9]', password):
            errors.append("Password must contain at least one number")
        
        # Confirm password
        if password != confirm_password:
            errors.append("Passwords do not match")
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('register.html')
        
        # Hash password
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        # Insert user
        connection = get_db_connection()
        if connection:
            try:
                cursor = connection.cursor()
                cursor.execute("""
                    INSERT INTO users (email, password_hash)
                    VALUES (%s, %s)
                """, (email, password_hash))
                connection.commit()
                cursor.close()
                connection.close()
                
                flash('Registration successful! Please login.', 'success')
                return redirect(url_for('login'))
            except Error as e:
                if 'Duplicate entry' in str(e):
                    flash('Email already registered', 'error')
                else:
                    flash('Registration error. Please try again.', 'error')
                return render_template('register.html')
        else:
            flash('Database connection error', 'error')
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page."""
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        if not email or not password:
            flash('Email and password are required', 'error')
            return render_template('login.html')
        
        # Hash password for comparison
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        # Check credentials
        connection = get_db_connection()
        if connection:
            cursor = connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT id, email FROM users 
                WHERE email = %s AND password_hash = %s
            """, (email, password_hash))
            user = cursor.fetchone()
            cursor.close()
            connection.close()
            
            if user:
                session['user_id'] = user['id']
                session['user_email'] = user['email']
                flash('Login successful!', 'success')
                return redirect(url_for('index'))
            else:
                flash('Invalid email or password', 'error')
        else:
            flash('Database connection error', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout user."""
    session.clear()
    flash('You have been logged out', 'success')
    return redirect(url_for('login'))

if __name__ == "__main__":
    init_db()
    app.run(debug=True)

