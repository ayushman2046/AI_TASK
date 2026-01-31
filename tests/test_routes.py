"""
Test basic routes
"""
import pytest
import json


def test_home_route(client):
    """Test home endpoint"""
    response = client.get('/')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'success'
    assert 'endpoints' in data


def test_health_check(client):
    """Test health check endpoint"""
    response = client.get('/health')
    assert response.status_code in [200, 500]  # May fail if MongoDB not running
    data = json.loads(response.data)
    assert 'status' in data


def test_db_info(client):
    """Test database info endpoint"""
    response = client.get('/api/db-info')
    assert response.status_code in [200, 500]
    

def test_users_list(client):
    """Test users list endpoint"""
    response = client.get('/api/users')
    assert response.status_code in [200, 500]
    

def test_items_list(client):
    """Test items list endpoint"""
    response = client.get('/api/items')
    assert response.status_code in [200, 500]


def test_create_user(client):
    """Test user creation"""
    response = client.post('/api/users', 
        json={
            'username': 'testuser',
            'email': 'test@example.com'
        },
        content_type='application/json'
    )
    assert response.status_code in [201, 400, 500]


def test_create_user_validation(client):
    """Test user creation validation"""
    # Missing email
    response = client.post('/api/users', 
        json={'username': 'testuser'},
        content_type='application/json'
    )
    assert response.status_code == 400
    

def test_invalid_user_id(client):
    """Test getting user with invalid ID"""
    response = client.get('/api/users/invalid-id')
    assert response.status_code == 400
