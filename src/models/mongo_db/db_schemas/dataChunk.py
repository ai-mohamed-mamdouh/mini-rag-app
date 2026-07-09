from bson import ObjectId
from typing import Optional
from pydantic import BaseModel, Field

class DataChunk(BaseModel):
    """DataChunk model representing a chunk of data in the database."""
    
    id: Optional[str] = Field(default=None, alias="_id")
    chunk_project_id: str = Field(..., description="Identifier for the associated project", min_length=1)

    chunk_order: str = Field(..., description="Unique identifier for the data chunk", min_length=1)
    chunk_text_content: str = Field(..., description="Content of the data chunk")
    chunk_metadata: dict = Field(default_factory=dict, description="Additional metadata for the data chunk")

    class Config:
        allow_population_by_field_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}

    @classmethod
    def get_index(cls):
        """Return the index for the chunk_project_id and chunk_order fields."""
        return [
            {
                "keys": [("chunk_project_id", 1)],
                "name": "chunk_project_id_index_1",
                "unique": False
            }
        ]
