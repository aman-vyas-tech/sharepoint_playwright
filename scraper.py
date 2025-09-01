import os
import requests
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from typing import List
from models import FileMetadata
from PyPDF2 import PdfReader


def scrape_pdfs(url: str, download: bool = False) -> List[FileMetadata]:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        print(f"Navigating to {url}")

        # Navigate to the URL
        try:
            page.goto(url, timeout=60000)
            page.wait_for_load_state("networkidle")
            print(f"Page loaded: {page.title()}")
        except Exception as e:
            print(f"Error navigating to {url}: {e}")
            browser.close()
            return []

        # Extract PDF file metadata
        files = []
        try:
            # Find all links on the page
            pdf_links = page.query_selector_all("a[href$='.pdf']")
            if not pdf_links:
                print("No PDF files found on the page.")
                browser.close()
                return files

            for link in pdf_links:
                name = link.inner_text() or "Unnamed PDF"
                download_url = link.get_attribute("href")

                # Generate a valid filename from the URL
                valid_filename = get_valid_filename(download_url)

                # Download the PDF file
                local_file_path = None
                if download and download_url:
                    try:
                        print(f"Downloading: {download_url}")
                        local_file_path = download_pdf(download_url, valid_filename)
                    except Exception as e:
                        print(f"Error downloading {download_url}: {e}")

                # Extract PDF metadata
                pdf_info = extract_pdf_info(local_file_path) if local_file_path else {}

                files.append(FileMetadata(
                    name=valid_filename,
                    size=pdf_info.get("size", "Unknown"),
                    modified="Unknown",  # Modified date is not available from the page
                    download_url=download_url,
                    pages=pdf_info.get("pages", "Unknown")
                ))

        except Exception as e:
            print(f"Error extracting PDF links: {e}")

        browser.close()
        print(f"Found {len(files)} PDF files.")
        for file in files:
            print(file)
        return files


def get_valid_filename(url: str) -> str:
    """Generate a valid filename from a URL."""
    parsed_url = urlparse(url)
    return os.path.basename(parsed_url.path)


def download_pdf(url: str, filename: str) -> str:
    """Download a PDF file and save it locally."""
    response = requests.get(url, stream=True)
    if response.status_code == 200:
        # Create a downloads directory if it doesn't exist
        os.makedirs("downloads", exist_ok=True)
        file_path = os.path.join("downloads", filename)
        with open(file_path, "wb") as f:
            f.write(response.content)
        print(f"Downloaded: {file_path}")
        return file_path
    else:
        raise Exception(f"Failed to download {url}, status code: {response.status_code}")


def extract_pdf_info(file_path: str) -> dict:
    """Extract metadata from a PDF file."""
    try:
        reader = PdfReader(file_path)
        num_pages = len(reader.pages)
        file_size = os.path.getsize(file_path) / 1024  # File size in KB
        return {
            "pages": num_pages,
            "size": f"{file_size:.2f} KB"
        }
    except Exception as e:
        print(f"Error extracting PDF info for {file_path}: {e}")
        return {}


# Example usage
scrape_pdfs(
    url="https://www.learningcontainer.com/sample-pdf-files-for-testing/",
    download=True
)