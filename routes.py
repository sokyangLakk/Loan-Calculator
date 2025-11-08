"""
routes.py - Defines all the routes for the Loan Calculator application.

This module contains all the route handlers for the application,
including the main pages and API endpoints for loan calculations.
"""
from flask import Blueprint, render_template, request, jsonify, current_app
import math
from models import save_loan_record, get_all_loans, save_loan_schedule

# Create a Blueprint for all routes
routes = Blueprint('routes', __name__)

# ===== Page Routes =====

@routes.route('/')
def home():
    """Render the home page.
    
    Returns:
        Rendered template for the home page.
    """
    return render_template('index.html')

@routes.route('/calculator')
def calculator():
    """Render the loan calculator page.
    
    Returns:
        Rendered template for the loan calculator.
    """
    return render_template('calculator.html')

@routes.route('/basic')
def basic():
    """Render the basic calculator page.
    
    Returns:
        Rendered template for the basic calculator.
    """
    return render_template('basic.html')

# ===== API Endpoints =====

@routes.route('/api/calculate', methods=['POST'])
def calculate_loan():
    """Handle loan calculation requests.
    
    Expected JSON payload:
    {
        'loan_amount': float,
        'interest_rate': float,
        'loan_term': int
    }
    
    Returns:
        JSON response with calculation results or error message.
    """
    try:
        data = request.get_json()
        
        # Input validation
        required_fields = ['loan_amount', 'interest_rate', 'loan_term']
        if not all(field in data for field in required_fields):
            return jsonify({
                'success': False,
                'error': 'Missing required fields'
            }), 400
            
        # Parse input values
        loan_amount = float(data['loan_amount'])
        interest_rate = float(data['interest_rate'])
        loan_term = int(data['loan_term'])
        
        # Calculate loan details
        monthly_rate = (interest_rate / 100) / 12
        
        if monthly_rate == 0:  # Handle 0% interest case
            monthly_payment = loan_amount / loan_term
        else:
            monthly_payment = (loan_amount * monthly_rate * (1 + monthly_rate) ** loan_term) / \
                            ((1 + monthly_rate) ** loan_term - 1)
            
        total_payment = monthly_payment * loan_term
        total_interest = total_payment - loan_amount
        
        # Prepare response
        result = {
            'monthly_payment': round(monthly_payment, 2),
            'total_interest': round(total_interest, 2),
            'total_payment': round(total_payment, 2),
            'loan_amount': round(loan_amount, 2),
            'interest_rate': round(interest_rate, 2),
            'loan_term': loan_term
        }
        
        # Save to database
        if save_loan_record(result):
            result['saved'] = True
        else:
            result['saved'] = False
            current_app.logger.warning("Failed to save loan record to database")
        
        return jsonify({
            'success': True,
            'data': result
        })
        
    except Exception as e:
        current_app.logger.error(f"Error in calculate_loan: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'An error occurred during calculation',
            'details': str(e)
        }), 500

@routes.route('/api/history', methods=['GET'])
def loan_history():
    """Retrieve loan calculation history.
    
    Returns:
        JSON response with list of previous loan calculations.
    """
    try:
        loans = get_all_loans()
        return jsonify({
            'success': True,
            'data': loans
        })
    except Exception as e:
        current_app.logger.error(f"Error retrieving loan history: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'Failed to retrieve loan history'
        }), 500

@routes.route('/api/test', methods=['GET'])
def test():
    """Test endpoint to verify the backend is working.
    
    Returns:
        JSON response with status information.
    """
    current_app.logger.info("Test endpoint called")
    return jsonify({
        'status': 'ok',
        'message': 'Backend is working!',
        'version': '1.0.0'
    })

@routes.route('/calculate', methods=['POST'])
def calculate():
    """Calculate loan and save to database"""
    data = request.get_json()
    print(f"📥 Received calculation request: {data}")
    
    try:
        # Input validation
        if not all(key in data for key in ['loan_amount', 'interest_rate', 'loan_term']):
            print("❌ Missing required fields")
            return jsonify({"error": "Missing required fields"}), 400

        loan_amount = float(data['loan_amount'])
        interest_rate = float(data['interest_rate'])
        loan_term = int(data['loan_term'])
        print(f"✅ Parsed inputs: amount={loan_amount}, rate={interest_rate}, term={loan_term}")

        if loan_amount <= 0 or interest_rate < 0 or loan_term <= 0:
            return jsonify({"error": "Invalid input values"}), 400

        # Calculate loan details
        monthly_rate = (interest_rate / 100) / 12
        
        if monthly_rate == 0:
            monthly_payment = loan_amount / loan_term
        else:
            monthly_payment = loan_amount * (monthly_rate * (1 + monthly_rate)**loan_term) / ((1 + monthly_rate)**loan_term - 1)

        total_payment = monthly_payment * loan_term
        total_interest = total_payment - loan_amount

        # Prepare loan data
        loan_data = {
            'loan_amount': round(loan_amount, 2),
            'interest_rate': round(interest_rate, 2),
            'loan_term': loan_term,
            'monthly_payment': round(monthly_payment, 2),
            'total_interest': round(total_interest, 2),
            'total_payment': round(total_payment, 2)
        }

        # Generate amortization schedule
        schedule_data = generate_amortization_schedule(
            loan_amount, monthly_payment, interest_rate, loan_term
        )

        # Save to database
        print(f"💾 Attempting to save loan data...")
        print(f"💾 Loan data to save: {loan_data}")
        
        loan_id = save_loan_record(loan_data)
        print(f"💾 save_loan_record returned: {loan_id}")
        
        if loan_id:
            print(f"✅ Loan saved with ID: {loan_id}")
            # Save schedule to loan_schedule table
            schedule_saved = save_loan_schedule(loan_id, schedule_data)
            print(f"📅 Schedule save result: {schedule_saved}")
            
            return jsonify({
                "success": True,
                "message": "Calculation successful",
                "data": loan_data,
                "schedule": schedule_data  # Send schedule to frontend
            })
        else:
            print(f"❌ Failed to save loan record - loan_id is None or False")
            # Return success anyway with calculation results (optional DB save)
            return jsonify({
                "success": True,
                "message": "Calculation successful (database save failed)",
                "data": loan_data,
                "schedule": schedule_data,
                "warning": "Results were not saved to database"
            })

    except ValueError as e:
        print(f"❌ ValueError: {str(e)}")
        return jsonify({"error": "Invalid input format"}), 400
    except Exception as e:
        print(f"❌ Exception in calculate: {str(e)}")
        current_app.logger.error(f"Calculation error: {str(e)}")
        return jsonify({"error": "An error occurred during calculation"}), 500

def generate_amortization_schedule(principal, monthly_payment, annual_rate, term_in_months):
    """Generate amortization schedule data"""
    monthly_rate = (annual_rate / 100) / 12
    balance = principal
    schedule = []
    
    for period in range(1, term_in_months + 1):
        interest_payment = balance * monthly_rate
        principal_payment = monthly_payment - interest_payment
        
        # Adjust for final payment
        if period == term_in_months:
            principal_payment = balance
            monthly_payment = principal_payment + interest_payment
            balance = 0
        else:
            balance -= principal_payment
        
        schedule.append({
            'period': period,
            'payment': round(monthly_payment, 2),
            'principal': round(principal_payment, 2),
            'interest': round(interest_payment, 2),
            'remaining_balance': round(max(0, balance), 2)
        })
    
    return schedule

@routes.route('/history', methods=['GET'])
def history():
    """Get loan history"""
    try:
        loans = get_all_loans()
        return jsonify({
            "success": True,
            "data": loans
        })
    except Exception as e:
        current_app.logger.error(f"History error: {str(e)}")
        return jsonify({"success": False, "message": "Failed to retrieve history"}), 500
