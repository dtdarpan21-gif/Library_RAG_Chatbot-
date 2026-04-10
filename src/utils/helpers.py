"""Utility helper functions."""

import hashlib
import os
from pathlib import Path
from typing import List, Optional, Dict, Any
import tiktoken
from .config import settings
from .logger import logger

def calculate_file_hash(file_path: str) -> str:
    """Calculate MD5 hash of a file."""
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

def validate_file_type(filename: str) -> bool:
    """Check if file type is allowed."""
    file_extension = Path(filename).suffix.lower().lstrip('.')
    return file_extension in settings.allowed_file_types

def validate_file_size(file_path: str) -> bool:
    """Check if file size is within limits."""
    file_size = os.path.getsize(file_path)
    max_size_bytes = settings.max_file_size_mb * 1024 * 1024
    return file_size <= max_size_bytes

def count_tokens(text: str, model: str = "gpt-4") -> int:
    """Count tokens in text using tiktoken."""
    try:
        encoding = tiktoken.encoding_for_model(model)
        return len(encoding.encode(text))
    except KeyError:
        # Fallback to cl100k_base encoding
        encoding = tiktoken.get_encoding("cl100k_base")
        return len(encoding.encode(text))

def truncate_text_by_tokens(text: str, max_tokens: int, model: str = "gpt-4") -> str:
    """Truncate text to fit within token limit."""
    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        encoding = tiktoken.get_encoding("cl100k_base")
    
    tokens = encoding.encode(text)
    if len(tokens) <= max_tokens:
        return text
    
    truncated_tokens = tokens[:max_tokens]
    return encoding.decode(truncated_tokens)

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe storage."""
    import re
    # Remove or replace invalid characters
    sanitized = re.sub(r'[<>:"/\|?*]', '_', filename)
    # Remove multiple consecutive underscores
    sanitized = re.sub(r'_+', '_', sanitized)
    # Limit length
    if len(sanitized) > 255:
        name, ext = os.path.splitext(sanitized)
        sanitized = name[:255-len(ext)] + ext
    return sanitized

def format_sources(sources: List[Dict[str, Any]]) -> str:
    """Format source citations for display."""
    if not sources:
        return ""
    
    formatted_sources = []
    for i, source in enumerate(sources, 1):
        source_info = f"[{i}] "
        if 'source' in source:
            source_info += f"{source['source']}"
        if 'page' in source:
            source_info += f" (Page {source['page']})"
        formatted_sources.append(source_info)
    
    return "\n\nSources:\n" + "\n".join(formatted_sources)

def extract_metadata_from_filename(filename: str) -> Dict[str, Any]:
    """Extract metadata from filename."""
    path = Path(filename)
    return {
        "filename": path.name,
        "extension": path.suffix.lower().lstrip('.'),
        "size_mb": os.path.getsize(filename) / (1024 * 1024) if os.path.exists(filename) else 0,
        "created_at": datetime.now().isoformat()
    }

class ContextWindow:
    """Manage context window for conversations."""
    
    def __init__(self, max_tokens: int = None):
        self.max_tokens = max_tokens or settings.max_context_length
    
    def trim_messages(self, messages: List[Dict[str, str]], model: str = "gpt-4") -> List[Dict[str, str]]:
        """Trim messages to fit within context window."""
        total_tokens = 0
        trimmed_messages = []
        
        # Process messages in reverse order (keep most recent)
        for message in reversed(messages):
            message_tokens = count_tokens(message.get("content", ""), model)
            if total_tokens + message_tokens <= self.max_tokens:
                trimmed_messages.insert(0, message)
                total_tokens += message_tokens
            else:
                break
        
        return trimmed_messages

from datetime import datetime
