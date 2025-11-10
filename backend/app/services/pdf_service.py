"""
PDF parsing service using Docling.

Handles PDF upload, parsing, and text extraction.
"""
import os
import uuid
from typing import Dict, Any, Optional
from pathlib import Path

from docling.document_converter import DocumentConverter
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions

from app.core.config import settings


class PDFService:
    """
    Service for parsing and extracting content from PDF files.

    Uses Docling library for advanced PDF parsing including:
    - Text extraction
    - Layout analysis
    - Table extraction
    - Figure/image extraction
    """

    def __init__(self):
        """Initialize PDF service with Docling converter."""
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self.cache_dir = Path(settings.PDF_CACHE_DIR)

        # Create directories if they don't exist
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        # Initialize Docling converter with PDF options
        pipeline_options = PdfPipelineOptions()
        pipeline_options.do_ocr = True  # Enable OCR for scanned PDFs
        pipeline_options.do_table_structure = True  # Extract table structure

        self.converter = DocumentConverter(
            format_options={
                InputFormat.PDF: pipeline_options,
            }
        )

    async def save_uploaded_file(self, file_content: bytes, filename: str) -> str:
        """
        Save uploaded PDF file to disk.

        Args:
            file_content: Binary content of the PDF file
            filename: Original filename

        Returns:
            str: Path to the saved file
        """
        # Generate unique ID for the file
        file_id = str(uuid.uuid4())
        file_extension = Path(filename).suffix
        new_filename = f"{file_id}{file_extension}"
        file_path = self.upload_dir / new_filename

        # Write file to disk
        with open(file_path, "wb") as f:
            f.write(file_content)

        return str(file_path)

    async def parse_pdf(self, file_path: str) -> Dict[str, Any]:
        """
        Parse PDF and extract structured content.

        Args:
            file_path: Path to the PDF file

        Returns:
            Dict containing:
                - content: Full text content
                - title: Extracted title (if available)
                - authors: List of authors (if available)
                - abstract: Abstract text (if available)
                - metadata: Additional metadata (page count, etc.)
        """
        try:
            # Convert PDF using Docling
            result = self.converter.convert(file_path)

            # Extract text content
            content = result.document.export_to_markdown()

            # Try to extract metadata
            metadata = {
                "page_count": len(result.document.pages) if hasattr(result.document, 'pages') else None,
                "has_tables": bool(result.document.tables) if hasattr(result.document, 'tables') else False,
                "has_figures": bool(result.document.pictures) if hasattr(result.document, 'pictures') else False,
            }

            # Try to extract title (usually first heading or from metadata)
            title = None
            if hasattr(result.document, 'title') and result.document.title:
                title = result.document.title
            # Fallback: try to get first heading from content
            elif content:
                lines = content.split('\n')
                for line in lines[:10]:  # Check first 10 lines
                    if line.strip().startswith('#'):
                        title = line.strip('#').strip()
                        break

            # Try to extract authors (if available in metadata)
            authors = None
            if hasattr(result.document, 'authors') and result.document.authors:
                authors = ", ".join(result.document.authors)

            # Try to extract abstract
            abstract = None
            if hasattr(result.document, 'abstract') and result.document.abstract:
                abstract = result.document.abstract

            return {
                "content": content,
                "title": title,
                "authors": authors,
                "abstract": abstract,
                "metadata": metadata,
            }

        except Exception as e:
            raise Exception(f"Error parsing PDF: {str(e)}")

    async def delete_paper(self, file_path: str) -> None:
        """
        Delete a paper file from disk.

        Args:
            file_path: Path to the file to delete
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            print(f"Error deleting file {file_path}: {str(e)}")

    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """
        Get basic file information.

        Args:
            file_path: Path to the file

        Returns:
            Dict with file info (size, extension, etc.)
        """
        path = Path(file_path)
        return {
            "filename": path.name,
            "size": path.stat().st_size if path.exists() else 0,
            "extension": path.suffix,
            "exists": path.exists(),
        }


# Global instance
pdf_service = PDFService()
