#!/usr/bin/env python3
"""
Simple script to run the Referral Management System.
Navigate to this directory and run: python run.py
"""

import sys
import os

# Add backend directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

# Import and run the app
from app import app

if __name__ == '__main__':
    print("="*50)
    print("Referral Management System")
    print("="*50)
    print("Access the application at: http://localhost:5000")
    print()
    print("Login Credentials:")
    print("Admin: username=admin, password=admin123")
    print("Demo User: username=demo_user, password=Password123")
    print()
    print("Press Ctrl+C to stop the server")
    print("="*50)
    
    app.run(debug=True, port=5000, host='0.0.0.0')