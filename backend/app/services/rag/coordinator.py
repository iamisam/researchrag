import hashlib
import uuid
import os
import asyncio
import certifi
from dotenv import load_dotenv
from motor.motor_asyncio import AsyncIOMotorClient
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document

load_dotenv()
class RAGCoordinator:
    def __init__(self):
        # 1. Initialize Local Embeddings (BGE-M3)
        self.embeddings = HuggingFaceEmbeddings(
            model_name="BAAI/bge-m3",
            model_kwargs={'device': 'cuda'},  # Switch to 'cuda' later if needed
            encode_kwargs={'normalize_embeddings': True}
        )

        # 2. Initialize Persistent ChromaDB
        self.vector_store = Chroma(
            collection_name="research_summaries",
            embedding_function=self.embeddings,
            persist_directory="./data/chroma_db"
        )

        # 3. Initialize Async MongoDB (Motor)
        self.mongo_client = AsyncIOMotorClient(
            os.getenv("MONGO_URI"), 
            tlsCAFile=certifi.where(),
        )
        self.db = self.mongo_client["research_rag"]
        self.doc_store = self.db["raw_assets"]
        self.papers_collection = self.db["processed_papers"]

    def generate_file_hash(self, file_bytes: bytes) -> str:
        """Create a unique SHA-256 signature for the file content."""
        return hashlib.sha256(file_bytes).hexdigest()

    async def ingest_assets(self, file_hash: str, file_name: str, type_name: str, summaries: list, raw_elements: list):
        """
        Orchestrates the double-write for a batch of summaries and raw elements.
        - file_hash: The parent ID of the document
        """
        tasks = []
        
        for idx, (summary, raw) in enumerate(zip(summaries, raw_elements)):
            # Generate a deterministic ID based on the file hash and index
            # This ensures if the same paper is uploaded, the chunk IDs match exactly
            chunk_id = f"{file_hash}_{type_name}_{idx}"
            
            # Prepare Vector Store Document
            doc = Document(
                page_content=summary,
                metadata={"file_hash": file_hash, "type": type_name, "chunk_id": chunk_id},
                id=chunk_id
            )
            
            # Add to ChromaDB (Runs in thread to avoid blocking event loop)
            tasks.append(asyncio.to_thread(self.vector_store.add_documents, [doc]))
            
            # Add to MongoDB
            mongo_payload = {
                "chunk_id": chunk_id,
                "file_hash": file_hash,
                "file_name": file_name,
                "type": type_name,
                "raw_content": raw,
                "summary": summary
            }
            # upsert=True prevents duplicate entries if the process is retried
            tasks.append(self.doc_store.update_one(
                {"chunk_id": chunk_id}, 
                {"$set": mongo_payload}, 
                upsert=True
            ))

        await asyncio.gather(*tasks)

    async def process_new_paper(self, file_name: str, file_bytes: bytes, processing_func):
        """
        Full pipeline entry point with deduplication check.
        - processing_func: The function that runs Extraction/Refinement/Summarization
        """
        file_hash = self.generate_file_hash(file_bytes)
        
        # 1. Deduplication Check
        existing_paper = await self.papers_collection.find_one({"file_hash": file_hash})
        if existing_paper:
            print(f"⏩ Skipping {file_name}: Paper already processed (ID: {file_hash})")
            return file_hash

        # 2. Run the Ingestion Pipeline (Phase 1, 2, 3)
        # This function should return: {'text': [], 'tables': [], 'images': [], 'summaries': {}}
        results = await processing_func(file_bytes)
        
        # 3. Trigger Double-Write for each asset type
        ingest_tasks = [
            self.ingest_assets(file_hash, file_name, "text", results['summaries']['text'], results['text']),
            self.ingest_assets(file_hash, file_name, "table", results['summaries']['table'], results['tables']),
            self.ingest_assets(file_hash, file_name, "image", results['summaries']['image'], results['images'])
        ]
        
        await asyncio.gather(*ingest_tasks)

        # 4. Log successful processing to paper registry
        await self.papers_collection.insert_one({
            "file_name": file_name,
            "file_hash": file_hash,
            "status": "completed"
        })
        
        print(f"✅ Full ingestion complete for: {file_name}")
        return file_hash
