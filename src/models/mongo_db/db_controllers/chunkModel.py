from  .baseDataModel import BaseDataModel
from src.models.mongo_db.db_schemas.dataChunk import DataChunk
from bson import ObjectId
class DataChunkModel(BaseDataModel):
    """DataChunkModel class for managing data chunks in the database."""
    
    def __init__(self, db_client: object) :
        super().__init__(db_client=db_client)

        self.data_chunk_collection = self.db_client[
            self.settings.MONGO_DB_NAME
        ][
            self.settings.MONGO_DATA_CHUNK_COLLECTION
        ]
    
    async def insert_new_data_chunk(self, data_chunk: DataChunk) -> DataChunk:
        """Insert a new data chunk into the database."""
        
        data_chunk_dict = data_chunk.dict(by_alias=True, exclude_none=True)
        result = await self.data_chunk_collection.insert_one(data_chunk_dict)
        data_chunk.id = str(result.inserted_id)

        return data_chunk

    async def get_data_chunk(self, chunk_id: str) -> DataChunk | None:
        """Retrieve a data chunk by its ID."""
        
        data_chunk_dict = await self.data_chunk_collection.find_one({"_id": ObjectId(chunk_id)})
        
        if data_chunk_dict:
            data_chunk_dict["_id"] = str(data_chunk_dict["_id"])
            return DataChunk(**data_chunk_dict)
        
        return None