"""
Test configuration and fixtures
"""
import pytest
import os
import sys
from dotenv import load_dotenv

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Load test environment
load_dotenv()

from app import create_app
from app.main.model import Database


@pytest.fixture
def app():
    """Create and configure a test Flask app"""
    # Set test configuration
    os.environ['FLASK_ENV'] = 'testing'
    os.environ['MONGO_DATABASE_NAME'] = 'test_db'
    
    app = create_app('testing')
    app.config['TESTING'] = True
    
    yield app
    
    # Cleanup after tests
    if hasattr(app, 'db'):
        # Drop test database
        app.db.client.drop_database('test_db')


@pytest.fixture
def client(app):
    """A test client for the app"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """A test runner for the app's CLI commands"""
    return app.test_cli_runner()


@pytest.fixture
def db(app):
    """Get database instance for testing"""
    return app.db


@pytest.fixture
def sample_job_post():
    """Sample job posting text"""
    return """
    Senior Python Developer - TechCorp Inc.
    
    We are looking for an experienced Python developer to join our team.
    
    Requirements:
    - 5+ years of Python development
    - Flask/Django experience
    - MongoDB or PostgreSQL
    - RESTful API development
    - Docker and AWS
    """


@pytest.fixture
def sample_resume():
    """Sample resume text"""
    return """
    John Doe
    Senior Software Engineer
    
    Experience:
    - 6 years of Python development
    - Built RESTful APIs with Flask
    - MongoDB database design
    - AWS deployment with Docker
    
    Skills: Python, Flask, MongoDB, Docker, AWS
    """
