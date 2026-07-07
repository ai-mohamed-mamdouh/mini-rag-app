"""API routes for file data operations."""

import aiofile
from fastapi.responses import JSONResponse
from fastapi import APIRouter, Depends, UploadFile, status, Request

from src.controllers import UploadController
from src.controllers import ProjectController
from src.controllers import ProcessController

from src.helpers.settings import get_settings,Settings
from src.helpers.response_messages import ResponseMessages
from src.interfaces.api.routes.schemas.data import ProcessRequest
from src.models.mongo_db.db_controllers.projectModel import ProjectModel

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
    project_model = ProjectModel(db_client=request.app.state.mongo_client)

    project = await project_model.get_or_insert_new_project(project_id=project_id)

    # Validate the incoming file before saving
    is_valid, message = UploadController().validate_upload_file(file=file)
    
    if not is_valid :
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={'message' : message}
        )

    project_controller = ProjectController()
    project_files_dir = project_controller.get_project_path(project_id)

    # Get a unique path for the uploaded file name
    file_path, unique_name = project_controller.get_unique_key(
        project_files_dir=project_files_dir,
         filename=file.filename)
    
    try :
        async with aiofile.async_open(file_path, 'wb') as f:
            while chunk := await file.read(get_settings().FILE_CHUNK_SIZE) :
                await f.write(chunk)

        return JSONResponse(
            content= {'message' : ResponseMessages.FILE_UPLOADED_SUCCESSFULLY.value}
        ),file_path, unique_name, project.id

    except Exception as e :
        # Return any file write error message
        return JSONResponse(
            content= {'message' : str(e) }
        )

@data_router.post('/process/{project_id}')
def process_file(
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

    # Convert the processed chunks into plain string documents for easier use downstream.
    string_documents = [doc.page_content for doc in split_docs if hasattr(doc, 'page_content')]

    return string_documents
