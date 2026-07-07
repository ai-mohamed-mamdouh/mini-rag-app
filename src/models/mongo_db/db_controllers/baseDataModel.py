from pydantic import BaseModel, Field
from src.helpers.settings import get_settings

class BaseDataModel :
    """BaseDataModel class for database models."""
    
    def __init__(self, db_client : object) :
        self.db_client = db_client
        self.settings = get_settings()  