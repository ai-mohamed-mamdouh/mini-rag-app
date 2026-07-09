from pymongo import IndexModel
from pydantic import BaseModel, Field
from src.models.enums.dataBaseEnum import dataBaseEnum
from src.models.mongo_db.db_schemas.asset import Asset
from src.models.mongo_db.db_controllers.baseDataModel import BaseDataModel

class AssetModel(BaseDataModel):
    def __init__(self, db_client: object) :
        super().__init__(db_client=db_client)
        self.database = self.db_client[self.settings.MONGO_DB_NAME]

        self.asset_collection = self.db_client[
            self.settings.MONGO_DB_NAME
        ][
            dataBaseEnum.MONGO_ASSET_COLLECTION.value
        ]
        
    @classmethod
    async def create_instance(cls, db_client):
        instance = cls(db_client)
        await instance.init_collections()
        return instance

    async def init_collections(self):
        """Initialize the project collection with indexes."""

        collection_name = dataBaseEnum.MONGO_ASSET_COLLECTION.value
        existing_collections = await self.database.list_collection_names()

        if collection_name not in existing_collections:
            await self.database.create_collection(collection_name)

        indexes = Asset.get_index()
        for index in indexes:
            await self.asset_collection.create_index(
                index["keys"],
                name=index["name"],
                unique=index.get("unique", False),
            )

    async def insert_new_asset(self, asset_data: Asset) -> Asset:
        """Insert a new asset into the database."""

        asset_dict = asset_data.dict(by_alias=True, exclude_none=True)
        result = await self.asset_collection.insert_one(asset_dict)
        asset_data.id = str(result.inserted_id)

        return asset_data
    
    async def get_all_project_assets(self, asset_project_id : str) :
        return await self.asset_collection.find({
            'asset_project_id' : asset_project_id
        }).to_list(length=None)
