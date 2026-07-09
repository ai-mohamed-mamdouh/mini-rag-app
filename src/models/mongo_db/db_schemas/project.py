from bson import ObjectId
from typing import Optional
from pydantic import BaseModel, Field

class Project(BaseModel):
    """Project model representing a project in the database."""
    
    id: Optional[str] = Field(default=None, alias="_id")
    project_id : str = Field(..., description="Unique identifier for the project", min_length=1)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

    @classmethod
    def get_index(cls):
        """Return the index for the project_id field."""
        return [
            {
                "keys": [("project_id", 1)],
                "name": "project_id_index_1",
                "unique": True
            }
        ]

    
    