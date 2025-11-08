# init_db.py - XAMPP VERSION
import pymysql
from config import Config

def init_database():
    print("🔧 Initializing database with XAMPP MySQL...")
    
    try:
        # Connect to MySQL server (without specifying a database first)
        connection = pymysql.connect(
            host=Config.MYSQL_HOST,
            port=Config.MYSQL_PORT,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        print("✅ Connected to MySQL/XAMPP successfully")

        with connection.cursor() as cursor:
            # Create database if it doesn't exist
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{Config.MYSQL_DB}`")
            print(f"✅ Database '{Config.MYSQL_DB}' created or already exists")
            
            # Switch to the database
            cursor.execute(f"USE `{Config.MYSQL_DB}`")
            
            # Create loans table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS `loans` (
                    `id` INT AUTO_INCREMENT PRIMARY KEY,
                    `loan_amount` DECIMAL(10, 2) NOT NULL,
                    `interest_rate` DECIMAL(5, 2) NOT NULL,
                    `loan_term` INT NOT NULL,
                    `monthly_payment` DECIMAL(10, 2) NOT NULL,
                    `total_interest` DECIMAL(10, 2) NOT NULL,
                    `total_payment` DECIMAL(10, 2) NOT NULL,
                    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
            """)
            print("✅ Table 'loans' created")
            
            # Create loan_schedule table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS `loan_schedule` (
                    `id` INT AUTO_INCREMENT PRIMARY KEY,
                    `loan_id` INT NOT NULL,
                    `period` INT NOT NULL,
                    `payment` DECIMAL(10, 2) NOT NULL,
                    `principal` DECIMAL(10, 2) NOT NULL,
                    `interest` DECIMAL(10, 2) NOT NULL,
                    `remaining_balance` DECIMAL(10, 2) NOT NULL,
                    FOREIGN KEY (loan_id) REFERENCES loans(id) ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
            """)
            print("✅ Table 'loan_schedule' created")
            
        connection.commit()
        print("🎉 Database initialization completed successfully!")
        
    except pymysql.err.OperationalError as e:
        print(f"❌ MySQL Connection Error: {e}")
        print("\n🔧 Troubleshooting tips:")
        print("1. Make sure XAMPP is running")
        print("2. Check that MySQL service is started")
        print("3. Verify MySQL port is 3306")
        print("4. Try: mysql -u root -p (in command prompt)")
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        if 'connection' in locals() and connection:
            connection.close()
            print("🔒 Connection closed")

if __name__ == '__main__':
    init_database()