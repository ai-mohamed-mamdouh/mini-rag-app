from bson import ObjectId
from typing import Optional
from pydantic import BaseModel, Field

class Project(BaseModel):
    """Project model representing a project in the database."""
    
    id: str | None = Field(default=None, alias="_id")
    # x:Optional[ObjectId]
    project_id : str = Field(..., description="Unique identifier for the project", min_length=1)

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}