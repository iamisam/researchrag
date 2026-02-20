from fastapi import APIRouter, HTTPException
from app.services.rag.coordinator import RAGCoordinator
import os

router = APIRouter(prefix="/api", tags=["health"])

@router.get("/health")
async def health_check():
    """Check if all services are running properly"""
    health_status = {
        "status": "healthy",
        "services": {}
    }
    
    try:
        coordinator = RAGCoordinator()
        
        # Test MongoDB connection
        try:
            # Ping MongoDB
            await coordinator.mongo_client.admin.command('ping')
            # Try to count documents
            count = await coordinator.papers_collection.count_documents({})
            health_status["services"]["mongodb"] = {
                "status": "connected",
                "documents": count
            }
        except Exception as e:
            health_status["status"] = "unhealthy"
            health_status["services"]["mongodb"] = {
                "status": "error",
                "error": str(e)
            }
        
        # Test ChromaDB connection
        try:
            # Try to get collection info
            collection = coordinator.vector_store._collection
            count = collection.count()
            health_status["services"]["chromadb"] = {
                "status": "connected",
                "vectors": count
            }
        except Exception as e:
            health_status["status"] = "unhealthy"
            health_status["services"]["chromadb"] = {
                "status": "error",
                "error": str(e)
            }
        
        # Check environment variables
        health_status["services"]["env"] = {
            "mongo_uri": "configured" if os.getenv("MONGO_URI") else "missing",
            "groq_api_key": "configured" if os.getenv("GROQ_API_KEY") else "missing"
        }
        
    except Exception as e:
        health_status["status"] = "unhealthy"
        health_status["error"] = str(e)
    
    # Return 503 if unhealthy
    if health_status["status"] == "unhealthy":
        raise HTTPException(status_code=503, detail=health_status)
    
    return health_status
