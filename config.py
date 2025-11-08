# config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'loan_calculator_secret_2024')
    MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
    MYSQL_USER = os.getenv('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')  # Empty for XAMPP
    MYSQL_DB = os.getenv('MYSQL_DB', 'loan_calculator')
    MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))

if __name__ == '__main__':
    print("🔧 Current MySQL Configuration:")
    print(f"   Host: {Config.MYSQL_HOST}")
    print(f"   User: {Config.MYSQL_USER}")
    print(f"   Password: {'*' * len(Config.MYSQL_PASSWORD) if Config.MYSQL_PASSWORD else 'Empty'}")
    print(f"   Database: {Config.MYSQL_DB}")
    print(f"   Port: {Config.MYSQL_PORT}")
