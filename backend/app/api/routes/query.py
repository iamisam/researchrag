from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from app.scripts.query_pipeline import QueryPipeline
from typing import Optional

router = APIRouter(prefix="/api", tags=["query"])

class QueryRequest(BaseModel):
    query: str
    file_hash: Optional[str] = None
    top_k: int = 20
    top_n: int = 5

@router.post("/query")
async def query_documents(request: QueryRequest):
    """Query the RAG system"""
    
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    try:
        pipeline = QueryPipeline()
        
        # Execute the query
        # Note: You'll need to add file_hash filtering to SearchEngine later
        result = await pipeline.execute(
            query_str=request.query,
            top_k=request.top_k,
            top_n=request.top_n
        )
        
        return {
            "status": "success",
            "query": request.query,
            "answer": result["answer"],
            "sources": result["sources"]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")

@router.get("/query")
async def query_documents_get(
    query: str = Query(..., description="The question to ask"),
    file_hash: Optional[str] = Query(None, description="Filter by document"),
    top_k: int = Query(20, description="Number of candidates to retrieve"),
    top_n: int = Query(5, description="Number of results after reranking")
):
    """Query the RAG system (GET method for simple queries)"""
    
    request = QueryRequest(
        query=query,
        file_hash=file_hash,
        top_k=top_k,
        top_n=top_n
    )
    
    return await query_documents(request)
