"""
models.py - Database models and operations for the Loan Calculator application.

This module handles all database interactions including:
- Database connection management
- CRUD operations for loan records
- Amortization schedule management
"""
import pymysql
from flask import g, current_app
from datetime import datetime

# ===== Database Connection =====

def get_db_connection():
    """
    Get a database connection using Flask's application context.
    
    Returns:
        pymysql.Connection: Database connection object or None if connection fails.
    """
    if 'db' not in g:
        try:
            g.db = pymysql.connect(
                host=current_app.config['MYSQL_HOST'],
                port=current_app.config['MYSQL_PORT'],
                user=current_app.config['MYSQL_USER'],
                password=current_app.config['MYSQL_PASSWORD'] or None,
                database=current_app.config['MYSQL_DB'],
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=True
            )
            current_app.logger.info("✅ Database connection established")
            return g.db
            
        except pymysql.err.OperationalError as e:
            current_app.logger.error(f"❌ Database connection error: {e}")
            if "Access denied" in str(e):
                try:
                    # Try without password if access denied
                    g.db = pymysql.connect(
                        host=current_app.config['MYSQL_HOST'],
                        port=current_app.config['MYSQL_PORT'],
                        user=current_app.config['MYSQL_USER'],
                        password=None,
                        database=current_app.config['MYSQL_DB'],
                        cursorclass=pymysql.cursors.DictCursor,
                        autocommit=True
                    )
                    current_app.logger.info("✅ Database connection established (no password)")
                    return g.db
                except Exception as e2:
                    current_app.logger.error(f"❌ Secondary database connection error: {e2}")
    
    return g.db if 'db' in g else None

# ===== Loan Operations =====

def save_loan_record(loan_data):
    """
    Save a loan record to the database.
    
    Args:
        loan_data (dict): Dictionary containing loan information.
            Required keys:
            - loan_amount (float)
            - interest_rate (float)
            - loan_term (int)
            - monthly_payment (float)
            - total_interest (float)
            - total_payment (float)
    
    Returns:
        int: The ID of the inserted record, or None if failed.
    """
    required_fields = [
        'loan_amount', 'interest_rate', 'loan_term',
        'monthly_payment', 'total_interest', 'total_payment'
    ]
    
    if not all(field in loan_data for field in required_fields):
        current_app.logger.error("❌ Missing required fields in loan_data")
        return None
    
    db = get_db_connection()
    if not db:
        current_app.logger.error("❌ No database connection available")
        return None
    
    try:
        with db.cursor() as cursor:
            sql = """
                INSERT INTO loans (
                    loan_amount, interest_rate, loan_term,
                    monthly_payment, total_interest, total_payment,
                    created_at
                ) VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            cursor.execute(sql, (
                loan_data['loan_amount'],
                loan_data['interest_rate'],
                loan_data['loan_term'],
                loan_data['monthly_payment'],
                loan_data['total_interest'],
                loan_data['total_payment'],
                datetime.now()
            ))
            
            loan_id = cursor.lastrowid
            current_app.logger.info(f"✅ Saved loan record with ID: {loan_id}")
            return loan_id
            
    except Exception as e:
        current_app.logger.error(f"❌ Error saving loan record: {e}")
        if db:
            db.rollback()
        return None

def get_all_loans(limit=50):
    """
    Retrieve all loan records from the database.
    
    Args:
        limit (int): Maximum number of records to return.
    
    Returns:
        list: List of dictionaries containing loan records, or empty list if error.
    """
    db = get_db_connection()
    if not db:
        current_app.logger.error("❌ No database connection available")
        return []
    
    try:
        with db.cursor() as cursor:
            cursor.execute("""
                SELECT 
                    id, loan_amount, interest_rate, loan_term,
                    monthly_payment, total_interest, total_payment,
                    DATE_FORMAT(created_at, '%Y-%m-%d %H:%i:%s') as created_at
                FROM loans 
                ORDER BY created_at DESC
                LIMIT %s
            """, (limit,))
            
            loans = cursor.fetchall()
            current_app.logger.info(f"Retrieved {len(loans)} loan records")
            return loans
            
    except Exception as e:
        current_app.logger.error(f"❌ Error retrieving loans: {e}")
        return []

# ===== Amortization Schedule Operations =====

def save_loan_schedule(loan_id, schedule_data):
    """
    Save the amortization schedule for a loan.
    
    Args:
        loan_id (int): The ID of the loan record.
        schedule_data (list): List of dictionaries containing schedule entries.
            Each entry should have:
            - month (int)
            - payment (float)
            - principal (float)
            - interest (float)
            - balance (float)
    
    Returns:
        bool: True if successful, False otherwise.
    """
    if not schedule_data or not isinstance(schedule_data, list):
        current_app.logger.error("❌ Invalid schedule data format")
        return False
    
    db = get_db_connection()
    if not db:
        current_app.logger.error("❌ No database connection available")
        return False
    
    try:
        with db.cursor() as cursor:
            # Create schedule table if it doesn't exist
            _ensure_schedule_table(cursor)
            
            # Insert schedule entries
            for entry in schedule_data:
                _insert_schedule_entry(cursor, loan_id, entry)
            
            current_app.logger.info(f"✅ Saved schedule for loan ID: {loan_id} with {len(schedule_data)} entries")
            return True
            
    except Exception as e:
        current_app.logger.error(f"❌ Error saving loan schedule: {e}")
        if db:
            db.rollback()
        return False

# ===== Private Helper Methods =====

def _ensure_schedule_table(cursor):
    """Ensure the loan_schedule table exists."""
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS loan_schedule (
            id INT AUTO_INCREMENT PRIMARY KEY,
            loan_id INT NOT NULL,
            month INT NOT NULL,
            payment DECIMAL(10, 2) NOT NULL,
            principal DECIMAL(10, 2) NOT NULL,
            interest DECIMAL(10, 2) NOT NULL,
            balance DECIMAL(10, 2) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (loan_id) REFERENCES loans(id) ON DELETE CASCADE,
            INDEX idx_loan_id (loan_id)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """)

def _insert_schedule_entry(cursor, loan_id, entry):
    """Insert a single schedule entry."""
    required_fields = ['month', 'payment', 'principal', 'interest', 'balance']
    if not all(field in entry for field in required_fields):
        raise ValueError("Missing required schedule entry fields")
    
    cursor.execute("""
        INSERT INTO loan_schedule 
        (loan_id, month, payment, principal, interest, balance)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (
        loan_id,
        entry['month'],
        entry['payment'],
        entry['principal'],
        entry['interest'],
        entry['balance']
    ))
