"""
Test MongoDB models
"""
import pytest
from app.models import UserModel, ItemModel, serialize_doc
from datetime import datetime
from bson import ObjectId


def test_user_model_create():
    """Test user model creation"""
    user = UserModel.create('testuser', 'test@example.com')
    assert user['username'] == 'testuser'
    assert user['email'] == 'test@example.com'
    assert 'created_at' in user
    assert 'updated_at' in user


def test_user_model_validation():
    """Test user model validation"""
    # Valid user
    is_valid, error = UserModel.validate({
        'username': 'testuser',
        'email': 'test@example.com'
    })
    assert is_valid
    assert error is None
    
    # Missing username
    is_valid, error = UserModel.validate({
        'email': 'test@example.com'
    })
    assert not is_valid
    assert 'username' in error.lower()
    
    # Invalid email
    is_valid, error = UserModel.validate({
        'username': 'testuser',
        'email': 'invalid-email'
    })
    assert not is_valid


def test_item_model_create():
    """Test item model creation"""
    item = ItemModel.create('Test Item', 'Description')
    assert item['name'] == 'Test Item'
    assert item['description'] == 'Description'
    assert 'created_at' in item


def test_serialize_doc():
    """Test document serialization"""
    doc = {
        '_id': ObjectId(),
        'name': 'Test',
        'created_at': datetime.now()
    }
    
    serialized = serialize_doc(doc)
    assert isinstance(serialized['_id'], str)
    assert isinstance(serialized['created_at'], str)
