from bson import ObjectId
from pydantic import BaseModel, Field
from typing import Optional

class DataChunk(BaseModel):
    """DataChunk model representing a chunk of data in the database."""
    
    # _id: ObjectId = Field(default_factory=ObjectId, alias="_id")
    id: Optional[str] = Field(default=None, alias="_id")
    chunk_project_id: str = Field(..., description="Identifier for the associated project", min_length=1)

    chunk_order: str = Field(..., description="Unique identifier for the data chunk", min_length=1)
    chunk_text_content: str = Field(..., description="Content of the data chunk")
    chunk_metadata: dict = Field(default_factory=dict, description="Additional metadata for the data chunk")

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}