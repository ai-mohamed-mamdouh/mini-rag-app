"""API routes for file data operations."""
import os
import aiofile
from annotated_types import doc
from fastapi.responses import JSONResponse
from fastapi import APIRouter, Depends, UploadFile, status, Request

from src.controllers import UploadController
from src.controllers import ProjectController
from src.controllers import ProcessController

from src.helpers.settings import get_settings,Settings
from src.helpers.response_messages import ResponseMessages
from src.interfaces.api.routes.schemas.data import ProcessRequest
from src.models.mongo_db.db_schemas.dataChunk import DataChunk
from src.models.mongo_db.db_schemas.asset import Asset
from src.models.mongo_db.db_controllers.projectModel import ProjectModel
from src.models.mongo_db.db_controllers.chunkModel import DataChunkModel
from src.models.mongo_db.db_controllers.assetModel import AssetModel

data_router = APIRouter(
    prefix='/data'
) 

@data_router.get('/health')
def data_health() : 
    """Simple health check for the data route."""
    return {'message' : 'data route is running '}


@data_router.post('/upload/{project_id}')
async def upload_file(
    request : Request,
    project_id : str,
    file : UploadFile,
    settings : Settings = Depends(get_settings)
    ) :
    """Upload a file for a project and save it with a unique name."""


    # Validate the incoming file before saving
    is_valid, message = UploadController().validate_upload_file(file=file)
    
    if not is_valid :
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={'message' : message}
        )
    
    # Get Or create the project in the database
    project_model = await ProjectModel.create_instance(db_client=request.app.state.mongo_client)
    project = await project_model.get_or_insert_new_project(project_id=project_id)

    project_controller = ProjectController()
    project_files_dir = project_controller.get_project_path(project_id)

    # Get a unique path for the uploaded file name
    file_path, unique_name = project_controller.get_unique_key(
        project_files_dir=project_files_dir,
         filename=file.filename)
    
    asset_model = await AssetModel.create_instance(db_client=request.app.state.mongo_client)
    
    try :
        async with aiofile.async_open(file_path, 'wb') as f:
            while chunk := await file.read(get_settings().FILE_CHUNK_SIZE) :
                await f.write(chunk)
            asset_data = Asset(
                asset_project_id=project_id,
                asset_name=unique_name,
                asset_size=os.path.getsize(file_path)
            )
            asset_record = await asset_model.insert_new_asset(asset_data)
                
        return JSONResponse(
            content= {'message' : ResponseMessages.FILE_UPLOADED_SUCCESSFULLY.value}
        ),file_path, asset_record.id

    except Exception as e :
        # Return any file write error message
        return JSONResponse(
            content= {'message' : str(e) }
        )

@data_router.post('/process/{project_id}')
async def process_file(
    request : Request,
    project_id : str,
    process_request : ProcessRequest ) :
    """Process an uploaded file and return its content as plain text chunks."""


    # Load the file contents as documents from the selected loader.
    documents = ProcessController(project_id=project_id).get_file_content(filename=process_request.file_name)

    # Split the documents into smaller, overlapping chunks.
    split_docs = ProcessController(project_id=project_id).split_documents(
        documents=documents,
        chunk_size=process_request.chunk_size,
        overlap_size=process_request.overlap_size
    )

    # Create DataChunk instances for each split document and prepare them for insertion into the database.
    chunks = [
        DataChunk(
            chunk_project_id=project_id,
            chunk_order=str(i),
            chunk_text_content=chunk.page_content,
            chunk_metadata=chunk.metadata
        ) for i, chunk in enumerate(split_docs)
    ]


    chunk_model = await DataChunkModel.create_instance(db_client=request.app.state.mongo_client)
    if process_request.do_reset :
        _ = await chunk_model.delete_chunks_by_project_id(project_id=project_id)
        
    chunk_count = await chunk_model.insert_many_chunks(chunks=chunks)

    return JSONResponse(
        content={'message': f'Added {chunk_count} data chunks for project {project_id} , reset = {process_request.do_reset}'}
    )