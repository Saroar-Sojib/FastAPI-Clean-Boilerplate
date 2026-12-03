from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class FileResponse(BaseModel):
    id: int
    owner_id: Optional[int]
    original_name: str
    content_type: Optional[str]
    size: int
    checksum_sha256: str
    create_date: datetime

    model_config = {"from_attributes": True}


class FileListResponse(BaseModel):
    data: List[FileResponse]
    page: int
    page_size: int
    total: int


class FileUrlResponse(BaseModel):
    id: int
    url: str
    expires_in: int = 3600
