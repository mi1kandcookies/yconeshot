"""Input validation utilities"""
from typing import List
from src.state import SourceDocument

def validate_source_documents(documents: List[SourceDocument]) -> bool:
    """
    Validate source documents have required fields.

    Args:
        documents: List of source documents

    Returns:
        True if valid, raises ValueError otherwise
    """
    if not documents:
        raise ValueError("At least one source document is required")

    for i, doc in enumerate(documents):
        if not doc.name:
            raise ValueError(f"Document {i} missing name")
        if not doc.type:
            raise ValueError(f"Document {i} missing type")
        if not doc.content:
            raise ValueError(f"Document {i} missing content")
        if not doc.timestamp:
            raise ValueError(f"Document {i} missing timestamp")

    return True
