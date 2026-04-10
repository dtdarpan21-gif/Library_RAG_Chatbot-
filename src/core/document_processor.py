"""Document processing and text chunking."""

import os
from typing import List, Dict, Any, Optional
from pathlib import Path
import pypdf
from docx import Document as DocxDocument
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from ..utils.config import settings
from ..utils.logger import logger
from ..utils.helpers import calculate_file_hash, validate_file_type, validate_file_size

class DocumentProcessor:
    """Process and chunk documents for RAG system."""
    
    def __init__(self):
        """Initialize document processor."""
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        self.processed_files = {}
    
    def load_document(self, file_path: str) -> Optional[Document]:
        """Load and extract text from a document."""
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return None
        
        if not validate_file_type(Path(file_path).name):
            logger.error(f"Unsupported file type: {file_path}")
            return None
        
        if not validate_file_size(file_path):
            logger.error(f"File size exceeds limit: {file_path}")
            return None
        
        try:
            file_extension = Path(file_path).suffix.lower()
            text = ""
            
            if file_extension == ".pdf":
                text = self._extract_pdf_text(file_path)
            elif file_extension == ".docx":
                text = self._extract_docx_text(file_path)
            elif file_extension in [".txt", ".md"]:
                text = self._extract_text_file(file_path)
            else:
                logger.error(f"Unsupported file extension: {file_extension}")
                return None
            
            if not text.strip():
                logger.warning(f"No text extracted from: {file_path}")
                return None
            
            # Create document with metadata
            metadata = {
                "source": str(file_path),
                "filename": Path(file_path).name,
                "file_type": file_extension.lstrip('.'),
                "file_size": os.path.getsize(file_path),
                "file_hash": calculate_file_hash(file_path)
            }
            
            document = Document(
                page_content=text,
                metadata=metadata
            )
            
            logger.info(f"Successfully loaded document: {Path(file_path).name}")
            return document
            
        except Exception as e:
            logger.error(f"Error loading document {file_path}: {e}")
            return None
    
    def _extract_pdf_text(self, file_path: str) -> str:
        """Extract text from PDF file."""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = pypdf.PdfReader(file)
                
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text.strip():
                        text += f"\n\n--- Page {page_num + 1} ---\n\n"
                        text += page_text
                        
        except Exception as e:
            logger.error(f"Error extracting PDF text: {e}")
            raise
        
        return text
    
    def _extract_docx_text(self, file_path: str) -> str:
        """Extract text from DOCX file."""
        text = ""
        try:
            doc = DocxDocument(file_path)
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text += paragraph.text + "\n"
                    
        except Exception as e:
            logger.error(f"Error extracting DOCX text: {e}")
            raise
        
        return text
    
    def _extract_text_file(self, file_path: str) -> str:
        """Extract text from plain text file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # Try with different encoding
            try:
                with open(file_path, 'r', encoding='latin-1') as file:
                    return file.read()
            except Exception as e:
                logger.error(f"Error reading text file with latin-1 encoding: {e}")
                raise
        except Exception as e:
            logger.error(f"Error reading text file: {e}")
            raise
    
    def chunk_document(self, document: Document) -> List[Document]:
        """Split document into chunks."""
        try:
            # Split the document
            chunks = self.text_splitter.split_documents([document])
            
            # Add chunk-specific metadata
            for i, chunk in enumerate(chunks):
                chunk.metadata.update({
                    "chunk_id": i,
                    "total_chunks": len(chunks)
                })
            
            logger.info(f"Split document into {len(chunks)} chunks")
            return chunks
            
        except Exception as e:
            logger.error(f"Error chunking document: {e}")
            return []
    
    def process_file(self, file_path: str) -> List[Document]:
        """Process a single file: load and chunk."""
        try:
            # Load document
            document = self.load_document(file_path)
            if not document:
                return []
            
            # Check if already processed (by file hash)
            file_hash = document.metadata.get("file_hash")
            if file_hash in self.processed_files:
                logger.info(f"File already processed: {Path(file_path).name}")
                return self.processed_files[file_hash]
            
            # Chunk document
            chunks = self.chunk_document(document)
            
            # Cache processed chunks
            self.processed_files[file_hash] = chunks
            
            logger.info(f"Successfully processed file: {Path(file_path).name} ({len(chunks)} chunks)")
            return chunks
            
        except Exception as e:
            logger.error(f"Error processing file {file_path}: {e}")
            return []
    
    def process_directory(self, directory_path: str) -> List[Document]:
        """Process all supported files in a directory."""
        try:
            all_chunks = []
            directory = Path(directory_path)
            
            if not directory.exists():
                logger.error(f"Directory not found: {directory_path}")
                return []
            
            # Find all supported files
            supported_extensions = [f".{ext}" for ext in settings.allowed_file_types]
            files = []
            
            for ext in supported_extensions:
                files.extend(directory.glob(f"**/*{ext}"))
            
            logger.info(f"Found {len(files)} supported files in {directory_path}")
            
            # Process each file
            for file_path in files:
                chunks = self.process_file(str(file_path))
                all_chunks.extend(chunks)
            
            logger.info(f"Processed {len(files)} files, created {len(all_chunks)} chunks total")
            return all_chunks
            
        except Exception as e:
            logger.error(f"Error processing directory {directory_path}: {e}")
            return []
    
    def get_file_metadata(self, file_path: str) -> Dict[str, Any]:
        """Get metadata for a file without processing it."""
        try:
            if not os.path.exists(file_path):
                return {}
            
            path = Path(file_path)
            stat = path.stat()
            
            return {
                "filename": path.name,
                "file_type": path.suffix.lower().lstrip('.'),
                "file_size": stat.st_size,
                "file_size_mb": round(stat.st_size / (1024 * 1024), 2),
                "created_time": stat.st_ctime,
                "modified_time": stat.st_mtime,
                "file_hash": calculate_file_hash(file_path)
            }
            
        except Exception as e:
            logger.error(f"Error getting file metadata: {e}")
            return {}

# Global instance
document_processor_instance = None

def get_document_processor() -> DocumentProcessor:
    """Get or create document processor instance."""
    global document_processor_instance
    if document_processor_instance is None:
        document_processor_instance = DocumentProcessor()
    return document_processor_instance
