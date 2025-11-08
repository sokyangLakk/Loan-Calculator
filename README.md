# Loan Calculator Web Application

A production-ready loan calculator web application built with Flask, featuring comprehensive amortization schedule calculations and a modern, responsive user interface.

## Features

- **Accurate Calculations**: Uses Python's `Decimal` for precise financial calculations with two-decimal-place accuracy
- **Flexible Payment Frequencies**: Supports monthly, bi-weekly, and weekly payment schedules
- **Multiple Compounding Frequencies**: Supports monthly, daily, and semi-annually compounding
- **Amortization Schedule**: Complete payment-by-payment breakdown showing principal, interest, and remaining balance
- **Database Persistence**: All calculations are stored in MariaDB/MySQL for record-keeping
- **Modern UI**: Bootstrap 5 responsive design with smooth animations
- **Comprehensive Testing**: Pytest test suite for API endpoint validation

## Technology Stack

- **Backend**: Flask 3.0, Flask-SQLAlchemy, Flask-Migrate
- **Database**: MariaDB (MySQL-compatible)
- **Frontend**: HTML5, CSS3, Bootstrap 5, Vanilla JavaScript
- **Testing**: pytest, pytest-flask
- **Environment**: python-dotenv

## Installation

### Prerequisites

- Python 3.11 or higher
- MariaDB or MySQL server
- pip (Python package manager)

### Setup Steps

1. **Clone or navigate to the project directory**:
   ```bash
   cd loan
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up environment variables**:
   - Copy `env.example` to `.env`:
     ```bash
     copy env.example .env  # Windows
     # or
     cp env.example .env    # Linux/Mac
     ```
   - Edit `.env` and configure your MySQL database connection:
     ```
     DATABASE_URL=mysql+pymysql://username:password@localhost/loan_calculator
     SECRET_KEY=your-secret-key-here
     ```
     Replace `username`, `password`, and adjust `host`/`port` as needed.

6. **Set up MySQL database** (choose one method):
   
   **Option A: Using the setup script (Recommended)**:
   ```bash
   python setup_mysql.py
   ```
   This script will create the database automatically if it doesn't exist.
   
   **Option B: Manual setup**:
   - Connect to MySQL:
     ```bash
     mysql -u root -p
     ```
   - Create the database:
     ```sql
     CREATE DATABASE loan_calculator CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
     EXIT;
     ```

7. **Initialize database tables**:
   ```bash
   flask db init
   flask db migrate -m "Initial migration"
   flask db upgrade
   ```
   
   Note: If you haven't run `flask db init` before, it will create a `migrations` folder. The `flask db upgrade` command will create all the tables in your MySQL database.

## Running the Application

### Development Mode

```bash
python app.py
```

The application will be available at `http://localhost:5000`

### Production Mode

For production, use a WSGI server like Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app:app
```

## Usage

1. **Open the application** in your web browser
2. **Enter loan details**:
   - Principal amount
   - Annual interest rate (as percentage)
   - Loan term in years
   - Payment frequency (monthly, bi-weekly, weekly)
   - Compounding frequency (monthly, daily, semi-annually)
   - Optional one-time fee
3. **Click "Calculate Loan"** to see results
4. **View results**:
   - Periodic payment amount
   - Total interest paid
   - Total cost (principal + fees + interest)
   - Complete amortization schedule

## API Endpoint

### POST `/api/calculate`

Calculate loan amortization schedule.

**Request Body** (JSON):
```json
{
  "principal": 100000,
  "annual_rate": 5.5,
  "term_years": 30,
  "payment_frequency": "monthly",
  "compounding_frequency": "monthly",
  "one_time_fee": 0
}
```

**Response** (JSON):
```json
{
  "payment": 567.79,
  "total_interest": 104404.40,
  "total_cost": 204404.40,
  "schedule": [
    {
      "period": 1,
      "payment": 567.79,
      "principal": 109.12,
      "interest": 458.67,
      "balance": 99890.88
    },
    ...
  ]
}
```

## Testing

Run the test suite:

```bash
pytest tests/
```

Run with verbose output:

```bash
pytest tests/ -v
```

Run specific test file:

```bash
pytest tests/test_calculator.py
```

## Project Structure

```
loan/
├── app.py                 # Main Flask application
├── models.py              # Database models
├── calculator.py          # Loan calculation logic
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── .gitignore            # Git ignore file
├── README.md             # This file
├── tests/
│   └── test_calculator.py # Pytest tests
├── templates/
│   └── index.html        # Main HTML template
└── static/
    ├── style.css         # Custom CSS styles
    └── script.js         # Frontend JavaScript
```

## Database Schema

### `loans` Table

- `id` (Integer, Primary Key)
- `principal` (Numeric 15,2)
- `annual_rate` (Numeric 5,2)
- `term_years` (Numeric 5,2)
- `payment_frequency` (String 20)
- `compounding_frequency` (String 20)
- `one_time_fee` (Numeric 15,2)
- `payment` (Numeric 15,2)
- `total_interest` (Numeric 15,2)
- `total_cost` (Numeric 15,2)
- `created_at` (DateTime)

## Calculation Details

The loan calculator uses the standard amortization formula:

**Periodic Payment**:
```
P = (r × PV) / (1 - (1 + r)^(-n))
```

Where:
- `P` = Periodic payment
- `r` = Periodic interest rate
- `PV` = Present value (principal + fees)
- `n` = Number of periods

The calculator handles different payment and compounding frequencies by adjusting the effective periodic rate accordingly.

## License

This project is provided as-is for educational and commercial use.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

