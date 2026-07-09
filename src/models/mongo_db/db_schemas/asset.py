from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId

class Asset(BaseModel) :
    id: Optional[str] = Field(default=None, alias="_id")
    asset_project_id : str = Field(..., description="Unique identifier for the project", min_length=1)
    asset_name : str
    asset_size : int = Field(default=None) 
    asset_config : dict = Field(default=None)
    asset_pushed_at : datetime = Field(default_factory=datetime.utcnow)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

    @classmethod
    def get_index(cls):
        """Return the index for the project_id field."""
        return [
            {
                "keys": [("asset_project_id", 1)],
                "name": "asset_project_id_index_1",
                "unique": False
            },
            {
                "keys": [("asset_project_id", 1)],
                "keys": [("asset_name", 1)],
                "name": "asset_project_id_name_index_1",
                "unique": True
            }
        ]