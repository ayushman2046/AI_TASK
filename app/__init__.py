"""
Flask Application Factory with MongoDB
"""
from flask import Flask
import os

# Import Database from main module
from app.main import Database
from app.main import config
from app.routes import main_bp

def create_app(config_name=None):
    """
    Application factory pattern for creating Flask app with MongoDB
    
    Args:
        config_name: Configuration environment (development, production, testing)
    
    Returns:
        Flask application instance
    """    
    app = Flask(__name__)
    
    app.config.from_object(config.config_by_name[config_name])
    
    # Initialize MongoDB Database
    database = Database(app)
    app.db = database

    app.register_blueprint(main_bp)

    
    return app


