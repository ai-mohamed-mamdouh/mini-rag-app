import os
from pathlib import Path
from uuid import uuid4
from src.controllers.BaseController import BaseController

class ProjectController(BaseController) :
    """Controller for project file directories and unique file naming."""

    def __init__(self) :
        super().__init__()

    def get_project_path(self, project_id : str) :
        """Return the path for a project and create it if missing."""
        project_dir = self.files_dir / project_id

        if not os.path.exists(project_dir) :
            os.makedirs(project_dir) 
        
        return project_dir

    def get_unique_key(self, project_files_dir: str | Path, filename: str) -> str:
        """Return a unique file path and name inside a project folder."""
        project_files_dir = Path(project_files_dir)
        project_files_dir.mkdir(parents=True, exist_ok=True)

        file_path = project_files_dir / filename
        unique_file_name = None
        
        while file_path.exists():
            stem = file_path.stem
            suffix = file_path.suffix

            unique_file_name = f"{stem}_{uuid4().hex[:8]}{suffix}"
            file_path = project_files_dir / unique_file_name

        if unique_file_name is None:
            unique_file_name = filename

        return str(file_path), unique_file_name
