"""
MongoDB Models and Helper Functions
Since MongoDB is schema-less, these are helper functions for data validation
"""
from datetime import datetime
from bson import ObjectId


class UserModel:
    """
    User model helper for MongoDB
    """
    collection_name = 'users'
    
    @staticmethod
    def create(username, email):
        """Create a new user document"""
        return {
            'username': username,
            'email': email,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
    
    @staticmethod
    def validate(data):
        """Validate user data"""
        required_fields = ['username', 'email']
        for field in required_fields:
            if field not in data:
                return False, f"Missing required field: {field}"
        
        if not isinstance(data['username'], str) or len(data['username']) < 3:
            return False, "Username must be at least 3 characters"
        
        if not isinstance(data['email'], str) or '@' not in data['email']:
            return False, "Invalid email format"
        
        return True, None
    
    @staticmethod
    def to_dict(document):
        """Convert MongoDB document to dictionary"""
        if document:
            document['_id'] = str(document['_id'])
            if 'created_at' in document:
                document['created_at'] = document['created_at'].isoformat()
            if 'updated_at' in document:
                document['updated_at'] = document['updated_at'].isoformat()
        return document


class ItemModel:
    """
    Item model helper for MongoDB
    """
    collection_name = 'items'
    
    @staticmethod
    def create(name, description=''):
        """Create a new item document"""
        return {
            'name': name,
            'description': description,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
    
    @staticmethod
    def validate(data):
        """Validate item data"""
        if 'name' not in data:
            return False, "Missing required field: name"
        
        if not isinstance(data['name'], str) or len(data['name']) < 1:
            return False, "Name must not be empty"
        
        return True, None
    
    @staticmethod
    def to_dict(document):
        """Convert MongoDB document to dictionary"""
        if document:
            document['_id'] = str(document['_id'])
            if 'created_at' in document:
                document['created_at'] = document['created_at'].isoformat()
            if 'updated_at' in document:
                document['updated_at'] = document['updated_at'].isoformat()
        return document


def serialize_doc(doc):
    """
    Helper function to serialize MongoDB document
    Converts ObjectId to string and datetime to ISO format
    """
    if doc is None:
        return None
    
    if isinstance(doc, list):
        return [serialize_doc(item) for item in doc]
    
    if isinstance(doc, dict):
        serialized = {}
        for key, value in doc.items():
            if isinstance(value, ObjectId):
                serialized[key] = str(value)
            elif isinstance(value, datetime):
                serialized[key] = value.isoformat()
            elif isinstance(value, dict):
                serialized[key] = serialize_doc(value)
            elif isinstance(value, list):
                serialized[key] = serialize_doc(value)
            else:
                serialized[key] = value
        return serialized
    
    return doc
