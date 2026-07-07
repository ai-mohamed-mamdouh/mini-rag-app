from  .baseDataModel import BaseDataModel
from src.models.mongo_db.db_schemas.dataChunk import DataChunk
from bson import ObjectId
from pymongo import InsertOne
from src.models.enums.dataBaseEnum import dataBaseEnum

class DataChunkModel(BaseDataModel):
    """DataChunkModel class for managing data chunks in the database."""
    
    def __init__(self, db_client: object) :
        super().__init__(db_client=db_client)

        self.data_chunk_collection = self.db_client[
            self.settings.MONGO_DB_NAME
        ][
            dataBaseEnum.MONGO_CHUNK_COLLECTION.value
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
    
    # insert batch of data chunks
    async def insert_many_chunks(self, chunks: list[DataChunk], batch_size: int = 100) -> int:
        """Insert multiple data chunks into the database and return the number of inserted chunks."""
        
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            chunk_dicts = [chunk.dict(by_alias=True, exclude_none=True) for chunk in batch]

            operations = [InsertOne(chunk_dict) for chunk_dict in chunk_dicts]
            result = await self.data_chunk_collection.bulk_write(operations)
        
        return len(chunks)
    
    async def delete_chunks_by_project_id(self, project_id: str) -> int:
        """Delete all data chunks associated with a specific project ID and return the number of deleted chunks."""
        
        result = await self.data_chunk_collection.delete_many({"chunk_project_id": project_id})
        return result.deleted_count