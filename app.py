# app.py - XAMPP VERSION
from flask import Flask, g, current_app
import pymysql
from config import Config

# Initialize the Flask application
def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__, 
                template_folder='flask_app/templates',
                static_folder='flask_app/static')
    app.config.from_object(Config)

    # Initialize database connection
    init_db(app)
    
    # Register blueprints
    register_blueprints(app)

    return app

def init_db(app):
    """Initialize database connection and create tables."""
    @app.teardown_appcontext
    def close_db(exception):
        """Close the database connection when the app context is torn down."""
        db = g.pop('db', None)
        if db is not None:
            db.close()
            print(" Database connection closed")

    # Create database tables if they don't exist
    with app.app_context():
        db = get_db()
        if db:
            create_tables(db)
            print("✅ Database connection verified on startup")
        else:
            print("⚠️  Warning: Could not connect to database on startup")

def get_db():
    """Get a database connection with retry logic."""
    if 'db' not in g:
        try:
            g.db = connect_to_db()
            print("✅ Successfully connected to MySQL database")
        except Exception as e:
            print(f"❌ Failed to connect to database: {e}")
            raise
    return g.db

def connect_to_db():
    """Establish database connection with retry logic."""
    app = current_app._get_current_object()
    try:
        # Try with password first
        return pymysql.connect(
            host=app.config['MYSQL_HOST'],
            port=app.config['MYSQL_PORT'],
            user=app.config['MYSQL_USER'],
            password=app.config['MYSQL_PASSWORD'] or None,
            database=app.config['MYSQL_DB'],
            cursorclass=pymysql.cursors.DictCursor
        )
    except pymysql.err.OperationalError as e:
        if "Access denied" in str(e):
            # Try without password if access denied
            return pymysql.connect(
                host=app.config['MYSQL_HOST'],
                port=app.config['MYSQL_PORT'],
                user=app.config['MYSQL_USER'],
                password=None,
                database=app.config['MYSQL_DB'],
                cursorclass=pymysql.cursors.DictCursor
            )
        raise

def create_tables(db):
    """Create database tables if they don't exist."""
    try:
        with db.cursor() as cursor:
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
            
            # Create loan_schedule table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS `loan_schedule` (
                    `id` INT AUTO_INCREMENT PRIMARY KEY,
                    `loan_id` INT NOT NULL,
                    `month` INT NOT NULL,
                    `payment` DECIMAL(10, 2) NOT NULL,
                    `principal` DECIMAL(10, 2) NOT NULL,
                    `interest` DECIMAL(10, 2) NOT NULL,
                    `balance` DECIMAL(10, 2) NOT NULL,
                    `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (`loan_id`) REFERENCES `loans`(`id`) ON DELETE CASCADE,
                    INDEX `idx_loan_id` (`loan_id`)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
            """)
            
            db.commit()
            print("✅ Database tables are ready")
    except Exception as e:
        print(f"❌ Error creating database tables: {e}")
        db.rollback()
        raise

def register_blueprints(app):
    """Register Flask blueprints."""
    from routes import routes
    app.register_blueprint(routes)

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)