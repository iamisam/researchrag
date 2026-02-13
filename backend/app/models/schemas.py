from pydantic import BaseModel
from typing import List, Optional

class DocumentMetadata(BaseModel):
    paper_id: str
    title: str
    authors: Optional[List[str]] = None
    year: Optional[int] = None

class Chunk(BaseModel):
    chunk_id: str
    content: str
    metadata: dict  # Stores page number, section name, paper_id

class QueryRequest(BaseModel):
    query: str
    filters: Optional[dict] = None

class Citation(BaseModel):
    claim: str
    source_id: str
    source_text: str
    page: int
