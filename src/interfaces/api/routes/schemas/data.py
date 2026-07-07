from typing import Optional
from pydantic import BaseModel, Field

class ProcessRequest( BaseModel ) :
    file_name : str
    chunk_size : Optional[int] = 500
    overlap_size : Optional[int] = 10
    do_reset : Optional[bool] = 0