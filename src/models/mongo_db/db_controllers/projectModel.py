from pymongo import IndexModel
from pydantic import BaseModel, Field
from src.models.enums.dataBaseEnum import dataBaseEnum
from src.models.mongo_db.db_schemas.project import Project
from src.models.mongo_db.db_controllers.baseDataModel import BaseDataModel

class ProjectModel(BaseDataModel):
    """ProjectModel class for managing project data in the database."""
    
    def __init__(self, db_client: object) :
        super().__init__(db_client=db_client)
        self.database = self.db_client[self.settings.MONGO_DB_NAME]
        self.project_collection = self.db_client[
            self.settings.MONGO_DB_NAME
        ][
            dataBaseEnum.MONGO_PROJECT_COLLECTION.value
        ]
        
    @classmethod
    async def create_instance(cls, db_client):
        instance = cls(db_client)
        await instance.init_collections()
        return instance

    async def init_collections(self):
        """Initialize the project collection with indexes."""

        collection_name = dataBaseEnum.MONGO_PROJECT_COLLECTION.value
        existing_collections = await self.database.list_collection_names()

        if collection_name not in existing_collections:
            await self.db_client.create_collection(collection_name)

        indexes = Project.get_index()
        for index in indexes:
            await self.project_collection.create_index(
                index["keys"],
                name=index["name"],
                unique=index.get("unique", False),
            )

    # Method to create a new project in the database
    async def insert_new_project(self, project_data: Project) -> Project:
        """Insert a new project into the database."""

        project_dict = project_data.dict(by_alias=True, exclude_none=True)
        result = await self.project_collection.insert_one(project_dict)
        project_data.id = str(result.inserted_id)

        return project_data
    
    # Get or create project by project_id
    async def get_or_insert_new_project(self, project_id: str) -> Project:
        """Get an existing project by project_id or insert a new one if it does not exist."""

        existing_project_dict = await self.project_collection.find_one(
            {"project_id": project_id}
        )

        if existing_project_dict:
            existing_project_dict["_id"] = str(existing_project_dict["_id"])
            return Project(**existing_project_dict)

        new_project = Project(project_id=project_id)

        project =  await self.insert_new_project(new_project)
        return project

    # Get all projects with pagination
    async def get_all_projects(
        self,
        page: int = 1,
        page_size: int = 10,
    ) -> tuple[list[Project], int]:
        """Retrieve all projects from the database with pagination."""

        page = max(page, 1)
        page_size = max(page_size, 1)

        total_documents = await self.project_collection.count_documents({})
        total_pages = (total_documents + page_size - 1) // page_size

        skip = (page - 1) * page_size

        cursor = (
            self.project_collection
            .find({})
            .skip(skip)
            .limit(page_size)
        )

        projects = []

        async for document in cursor:
            document["_id"] = str(document["_id"])
            projects.append(Project(**document))

        return projects, total_pages