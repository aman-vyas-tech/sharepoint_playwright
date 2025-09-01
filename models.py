from pydantic import BaseModel

class SharePointRequest(BaseModel):
    url: str
    username: str
    password: str
    download: bool = False

class FileMetadata(BaseModel):
    name: str
    size: str
    modified: str
    download_url: str