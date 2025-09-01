from fastapi import FastAPI
from models import SharePointRequest, FileMetadata
from scraper import scrape_sharepoint
from typing import List

app = FastAPI()

@app.post("/scrape", response_model=List[FileMetadata])
def scrape_endpoint(request: SharePointRequest):
    return scrape_sharepoint(
        url=request.url,
        username=request.username,
        password=request.password,
        download=request.download
    )