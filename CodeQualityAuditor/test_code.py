# test_code.py - Comprehensive test with various issues
# This file contains intentional code quality issues for testing

# SECURITY ISSUES
password = "super_secret_password_123"  # Hardcoded password
api_key = "sk_live_1234567890abcdef"    # Hardcoded API key
database_url = "postgresql://user:pass@localhost/db"  # Hardcoded credentials

# STYLE ISSUES
def very_long_function_name_with_many_words_that_violates_naming_conventions():
    # This line is intentionally very long to test the line length checker and should trigger a style warning because it exceeds the recommended character limit
    result = 1 + 2 + 3 + 4 + 5 + 6 + 7 + 8 + 9 + 10
    return result

# COMPLEXITY ISSUES  
def function_with_too_many_parameters(first, second, third, fourth, fifth, sixth, seventh, eighth):
    # Too many parameters - complexity issue
    total = first + second + third + fourth + fifth + sixth + seventh + eighth
    return total

def very_long_function():
    # Function that's too long
    step1 = "Perform first operation"
    step2 = "Perform second operation" 
    step3 = "Perform third operation"
    step4 = "Perform fourth operation"
    step5 = "Perform fifth operation"
    step6 = "Perform sixth operation"
    step7 = "Perform seventh operation"
    step8 = "Perform eighth operation"
    step9 = "Perform ninth operation"
    step10 = "Perform tenth operation"
    result = step1 + step2 + step3 + step4 + step5 + step6 + step7 + step8 + step9 + step10
    return result

# BEST PRACTICE ISSUES
try:
    risky_operation()
except:  # Bare except - should be except Exception:
    print("An error occurred")

from os import *  # Wildcard import - bad practice

# SECURITY VULNERABILITY
def get_user_data(user_input):
    import sqlite3
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    # SQL injection vulnerability
    cursor.execute("SELECT * FROM users WHERE id = " + user_input)
    return cursor.fetchall()

# More style issues  
x=5  # No spaces around operator
y = 10 
print(x+y)  # Missing spaces

print("Test file with comprehensive code quality issues")