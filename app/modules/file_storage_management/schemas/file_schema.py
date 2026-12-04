from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel

# Lifetime of the signed links returned in file responses.
FILE_URL_EXPIRES_SECONDS = 3600


class FileResponse(BaseModel):
    id: int
    owner_id: Optional[int]
    original_name: str
    content_type: Optional[str]
    size: int
    checksum_sha256: str
    create_date: datetime
    # Signed, time-limited path (no host): "/<bucket>/<key>?X-Amz-...".
    # The client prefixes the storage base URL. Fetch again once it expires.
    file_path: str
    file_path_expires_in: int = FILE_URL_EXPIRES_SECONDS

    model_config = {"from_attributes": True}


class FileListResponse(BaseModel):
    data: List[FileResponse]
    page: int
    page_size: int
    total: int


class FileUrlResponse(BaseModel):
    id: int
    file_path: str
    expires_in: int = FILE_URL_EXPIRES_SECONDS
