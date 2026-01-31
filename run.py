"""
Application Entry Point
Run this file to start the Flask development server with MongoDB
"""
from app import create_app
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Create Flask application instance

app = create_app(os.getenv('ENV', "dev"))

if __name__ == '__main__':
    
    # Run the application
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
