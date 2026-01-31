"""
MongoDB Database Model
"""
from pymongo import MongoClient


class Database:
    """
    MongoDB Database connection handler
    """
    def __init__(self, app):
        db_host = app.config['MONGO_DATABASE_HOST']
        db_port = app.config['MONGO_DATABASE_PORT']
        db_name = app.config['MONGO_DATABASE_NAME']
        username = app.config['MONGO_DATABASE_USERNAME']
        password = app.config['MONGO_DATABASE_PASSWORD']

        # Build connection string
        if username and password:
            connection_string = f"mongodb://{username}:{password}@{db_host}:{db_port}/{db_name}"
        else:
            connection_string = f"mongodb://{db_host}:{db_port}/{db_name}"
        
        try:
            self.client = MongoClient(connection_string)
            self.db = self.client[db_name]
            # Test connection
            self.client.admin.command('ping')
            print("✅ MongoDB connection established successfully.")
            print(f"📊 Database: {db_name}")
            print(f"🔗 Host: {db_host}:{db_port}")
        except Exception as e:
            print("❌ Failed to establish MongoDB connection:", str(e))
            self.client = None
            self.db = None

    def get_collection(self, collection_name):
        """Get a specific collection from the database"""
        return self.db[collection_name]
