"""
Database Setup Script for Stock Portfolio Manager
Run this script to verify MySQL connection and create the database
"""
import mysql.connector
from mysql.connector import Error
import config

def test_mysql_connection():
    """Test if MySQL is running and accessible."""
    print("🔍 Testing MySQL connection...")
    print(f"   Host: {config.DB_HOST}")
    print(f"   User: {config.DB_USER}")
    print(f"   Port: {config.DB_PORT}")
    
    try:
        connection = mysql.connector.connect(
            host=config.DB_HOST,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            port=config.DB_PORT
        )
        
        if connection.is_connected():
            db_info = connection.get_server_info()
            print(f"✅ Successfully connected to MySQL Server version {db_info}")
            
            cursor = connection.cursor()
            cursor.execute("SELECT DATABASE();")
            record = cursor.fetchone()
            current_db = record[0] if record and record[0] else 'None'
            print(f"   Current database: {current_db}")
            
            cursor.close()
            connection.close()
            return True
            
    except Error as e:
        print(f"❌ Error connecting to MySQL: {e}")
        print("\n💡 Troubleshooting tips:")
        print("   1. Make sure XAMPP MySQL is running (start it from XAMPP Control Panel)")
        print("   2. Check if MySQL is using the default port 3306")
        print("   3. Verify the username and password in config.py")
        print("   4. Default XAMPP credentials: user='root', password='' (empty)")
        return False

def create_database():
    """Create the stock_portfolio database and tables."""
    print("\n📦 Creating database and tables...")
    
    try:
        connection = mysql.connector.connect(
            host=config.DB_HOST,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            port=config.DB_PORT
        )
        
        cursor = connection.cursor()
        
        # Create database
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {config.DB_NAME}")
        print(f"✅ Database '{config.DB_NAME}' created/verified")
        
        cursor.execute(f"USE {config.DB_NAME}")
        
        # Create trades table
        cursor.execute("""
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
            )
        """)
        print("✅ Table 'trades' created/verified")
        
        # Create last_prices table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS last_prices (
                symbol VARCHAR(20) PRIMARY KEY,
                last_price DECIMAL(15, 2) NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
        """)
        print("✅ Table 'last_prices' created/verified")
        
        connection.commit()
        cursor.close()
        connection.close()
        
        print("\n🎉 Database setup completed successfully!")
        return True
        
    except Error as e:
        print(f"❌ Error creating database: {e}")
        return False

def insert_sample_data():
    """Insert sample trades for testing (optional)."""
    print("\n📝 Would you like to insert sample data for testing? (y/n): ", end='')
    choice = input().lower()
    
    if choice != 'y':
        print("Skipping sample data insertion.")
        return
    
    try:
        connection = mysql.connector.connect(
            host=config.DB_HOST,
            user=config.DB_USER,
            password=config.DB_PASSWORD,
            database=config.DB_NAME,
            port=config.DB_PORT
        )
        
        cursor = connection.cursor()
        
        # Sample trades
        sample_trades = [
            ('2024-01-15', 'AAPL', 'BUY', 100, 150.50),
            ('2024-01-20', 'AAPL', 'BUY', 50, 155.75),
            ('2024-02-01', 'MSFT', 'BUY', 75, 380.25),
            ('2024-02-15', 'GOOGL', 'BUY', 30, 140.60),
            ('2024-03-01', 'AAPL', 'SELL', 25, 160.00),
        ]
        
        cursor.executemany("""
            INSERT INTO trades (date, symbol, type, quantity, price_per_unit)
            VALUES (%s, %s, %s, %s, %s)
        """, sample_trades)
        
        # Sample last prices
        sample_prices = [
            ('AAPL', 165.50),
            ('MSFT', 395.75),
            ('GOOGL', 145.20),
        ]
        
        cursor.executemany("""
            INSERT INTO last_prices (symbol, last_price)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE last_price = VALUES(last_price)
        """, sample_prices)
        
        connection.commit()
        print(f"✅ Inserted {cursor.rowcount} sample trades")
        
        cursor.close()
        connection.close()
        
    except Error as e:
        print(f"❌ Error inserting sample data: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("  STOCK PORTFOLIO MANAGER - Database Setup")
    print("=" * 60)
    
    # Test connection
    if test_mysql_connection():
        # Create database and tables
        if create_database():
            # Optionally insert sample data
            insert_sample_data()
            
            print("\n" + "=" * 60)
            print("✅ Setup complete! You can now run the application:")
            print("   python app.py")
            print("=" * 60)
        else:
            print("\n⚠️  Database creation failed. Please check the errors above.")
    else:
        print("\n⚠️  MySQL connection failed. Please fix the connection issues first.")
