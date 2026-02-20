from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.rag.coordinator import RAGCoordinator
from app.services.ingestion.unstructured_loader import partition_research_paper
from app.services.ingestion.section_parser import SectionParser
from app.services.ingestion.summarizer import MultimodalSummarizer
import asyncio

router = APIRouter(prefix="/api", tags=["ingestion"])

async def full_ingestion_pipeline(file_bytes: bytes, filename: str):
    """
    Full ingestion pipeline for uploaded PDFs
    """
    # 1. Extraction & Refinement
    text_els, table_els, image_els = partition_research_paper(file_bytes, paper_name=filename)
    parser = SectionParser()
    refined_text = parser.refine_elements(text_els)
    
    # 2. Summarization with rate limiting
    summarizer = MultimodalSummarizer()
    
    # Process in chunks to avoid rate limits
    text_sums = []
    chunk_size = 3
    for i in range(0, len(refined_text), chunk_size):
        chunk = refined_text[i:i+chunk_size]
        chunk_sums = await summarizer.summarize_texts_batch(chunk)
        text_sums.extend(chunk_sums)
        if i + chunk_size < len(refined_text):
            await asyncio.sleep(15)
    
    table_sums = []
    chunk_size = 2
    for i in range(0, len(table_els), chunk_size):
        chunk = table_els[i:i+chunk_size]
        chunk_sums = await summarizer.summarize_tables_batch(chunk)
        table_sums.extend(chunk_sums)
        if i + chunk_size < len(table_els):
            await asyncio.sleep(15)
    
    image_sums = await summarizer.summarize_image_batch(image_els)
    
    return {
        'text': refined_text,
        'tables': table_els,
        'images': image_els,
        'summaries': {
            'text': text_sums,
            'table': table_sums,
            'image': image_sums
        }
    }

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a PDF document"""
    
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    
    # Validate file size (e.g., max 50MB)
    content = await file.read()
    if len(content) > 50 * 1024 * 1024:  # 50MB
        raise HTTPException(status_code=400, detail="File too large (max 50MB)")
    
    try:
        coordinator = RAGCoordinator()
        
        # Process the document
        file_hash = await coordinator.process_new_paper(
            file_name=file.filename,
            file_bytes=content,
            processing_func=lambda b: full_ingestion_pipeline(b, file.filename)
        )
        
        return {
            "status": "success",
            "file_hash": file_hash,
            "filename": file.filename,
            "message": f"Successfully processed {file.filename}"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

@router.get("/documents")
async def list_documents():
    """List all processed documents"""
    try:
        coordinator = RAGCoordinator()
        papers = await coordinator.papers_collection.find().to_list(100)
        
        return {
            "count": len(papers),
            "documents": [
                {
                    "file_name": p["file_name"],
                    "file_hash": p["file_hash"],
                    "status": p["status"]
                }
                for p in papers
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch documents: {str(e)}")

@router.delete("/documents/{file_hash}")
async def delete_document(file_hash: str):
    """Delete a document and its chunks"""
    try:
        coordinator = RAGCoordinator()
        
        # Delete from papers collection
        paper_result = await coordinator.papers_collection.delete_one({"file_hash": file_hash})
        
        # Delete from raw_assets
        chunks_result = await coordinator.doc_store.delete_many({"file_hash": file_hash})
        
        # Delete from ChromaDB
        # Note: ChromaDB delete by metadata filter
        coordinator.vector_store.delete(where={"file_hash": file_hash})
        
        if paper_result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Document not found")
        
        return {
            "status": "success",
            "file_hash": file_hash,
            "chunks_deleted": chunks_result.deleted_count
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete document: {str(e)}")
