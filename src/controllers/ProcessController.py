import os
from src.controllers.BaseController import BaseController
from src.controllers.ProjectController import ProjectController

from langchain_community.document_loaders import TextLoader, PyPDFLoader 
from langchain_text_splitters import RecursiveCharacterTextSplitter

class ProcessController(BaseController) :
    """Controller for processing data files."""

    def __init__(self, project_id : str) :
        super().__init__()

        # Store the project context so file lookups are scoped correctly.
        self.project_id = project_id
        self.project_path = ProjectController().get_project_path(project_id=project_id)


    def get_file_extension(self, filename : str) -> str :
        """Return the file extension of a given filename."""

        # Split the filename from its extension and return the suffix.
        file_extension = os.path.splitext(filename)[-1]
        return file_extension


    def  get_loader(self, filename : str) :
        """Return the appropriate loader based on the file extension."""

        # Resolve the extension and build the full file path.
        file_extension = self.get_file_extension(filename=filename)
        file_path = self.project_path / filename

        # Use the matching loader for text and PDF files.
        if file_extension == '.txt' :
            return TextLoader(file_path)
        elif file_extension == '.pdf' :
            return PyPDFLoader(file_path)
        else :
            raise ValueError(f"Unsupported file type: {file_extension}")


    def get_file_content(self, filename : str) -> list :
        """Return the content of a file as a list of documents."""

        # Load the file through the selected loader.
        loader = self.get_loader(filename=filename)
        documents = loader.load()

        return documents


    def split_documents(self, documents : list, chunk_size : int , overlap_size : int) -> list :
        """Split documents into chunks based on the specified chunk size and overlap size."""

        # Configure the text splitter to create overlapping chunks.
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=overlap_size,
            length_function=len # Use the built-in len function to measure the length of the text by characters.
        )

        # Break the loaded documents into smaller pieces.
        split_docs = text_splitter.split_documents(documents)
        return split_docs
    