import os
from pathlib import Path

from src.helpers.settings import get_settings

class BaseController :
    """Base controller for shared setup.

    Loads common settings and ensures the app file storage folder exists.
    Provides `self.settings`, `self.base_dir`, and `self.files_dir` for use in
    subclasses.
    """

    def __init__(self) :
        self.settings = get_settings()

        self.base_dir = Path(__file__).resolve().parents[2]
        self.files_dir = self.base_dir / "assets" / "files"

        self.files_dir.mkdir(parents=True, exist_ok=True)