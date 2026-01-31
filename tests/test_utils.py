"""
Test utility functions
"""
import pytest
from app.utils import is_valid_url, is_valid_pdf
from app.utils.email_templates import EmailTemplate
from io import BytesIO


def test_is_valid_url():
    """Test URL validation"""
    assert is_valid_url("https://www.example.com")
    assert is_valid_url("http://example.com/job/123")
    assert not is_valid_url("not-a-url")
    assert not is_valid_url("")


def test_email_template_parsing():
    """Test email template parsing"""
    plain_text = """
    Subject: Application for Python Developer
    
    Dear Hiring Manager,
    
    I am writing to express my interest in the position.
    
    Best regards,
    John Doe
    """
    
    result = EmailTemplate.parse_plain_text_email(plain_text)
    assert 'subject' in result
    assert 'greeting' in result
    assert 'intro' in result
    

def test_email_template_format():
    """Test email template formatting"""
    plain_text = "Subject: Test Job\n\nDear Hiring Manager,\n\nI am interested.\n\nBest regards"
    
    result = EmailTemplate.format_email(plain_text)
    assert 'html' in result
    assert 'plain_text' in result
    assert 'subject' in result
    assert len(result['html']) > len(plain_text)  # HTML is longer
