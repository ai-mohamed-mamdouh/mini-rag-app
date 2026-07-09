from enum import Enum

class dataBaseEnum(str, Enum):
    """Enumeration for database-related constants."""
    MONGO_PROJECT_COLLECTION = "projects"  
    MONGO_CHUNK_COLLECTION = "chunks"  
    MONGO_ASSET_COLLECTION = "assets"  