"""
MongoClient - MongoDB database client.
"""

import logging
from typing import Any, List, Optional, Dict

from test_framework.clients.base_client import BaseClient

logger = logging.getLogger(__name__)

try:
    from pymongo import MongoClient as PyMongoClient
    from pymongo.database import Database
    from pymongo.collection import Collection
    MONGO_AVAILABLE = True
except ImportError:
    MONGO_AVAILABLE = False
    logger.warning("PyMongo not installed. Install with: pip install pymongo")


class MongoClient(BaseClient):
    """
    MongoDB database client.
    
    Usage:
        client = MongoClient(
            connection_string="mongodb://localhost:27017",
            database="test_db"
        )
        
        # Find documents
        users = client.find("users", {"active": True})
        
        # Insert
        client.insert_one("users", {"name": "John"})
        
        client.close()
    """
    
    def __init__(self, **settings):
        if not MONGO_AVAILABLE:
            raise ImportError("PyMongo is not installed")
        
        super().__init__(**settings)
        
        self.connection_string = settings.get('connection_string', settings.get('url', ''))
        self.database_name = settings.get('database', 'test')
        
        self._connect()
    
    def _connect(self) -> None:
        """Create MongoDB connection."""
        self.client = PyMongoClient(self.connection_string)
        self.db: Database = self.client[self.database_name]
        logger.info(f"MongoDB connection established: {self.database_name}")
    
    def get_collection(self, name: str) -> "Collection":
        """Get a collection by name."""
        return self.db[name]
    
    def find(self, collection: str, query: Dict = None, **kwargs) -> List[Dict]:
        """Find documents in collection."""
        return list(self.get_collection(collection).find(query or {}, **kwargs))
    
    def find_one(self, collection: str, query: Dict = None) -> Optional[Dict]:
        """Find single document."""
        return self.get_collection(collection).find_one(query or {})
    
    def insert_one(self, collection: str, document: Dict) -> Any:
        """Insert single document."""
        result = self.get_collection(collection).insert_one(document)
        return result.inserted_id
    
    def insert_many(self, collection: str, documents: List[Dict]) -> List[Any]:
        """Insert multiple documents."""
        result = self.get_collection(collection).insert_many(documents)
        return result.inserted_ids
    
    def update_one(self, collection: str, query: Dict, update: Dict) -> int:
        """Update single document."""
        result = self.get_collection(collection).update_one(query, {"$set": update})
        return result.modified_count
    
    def delete_one(self, collection: str, query: Dict) -> int:
        """Delete single document."""
        result = self.get_collection(collection).delete_one(query)
        return result.deleted_count
    
    def close(self) -> None:
        """Close MongoDB connection."""
        self.client.close()
        logger.info("MongoDB connection closed")
