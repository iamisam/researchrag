import os
import certifi
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

class SearchEngine:
    def __init__(self):
        # 1. Reuse your established embedding model
        self.embeddings = HuggingFaceEmbeddings(
            model_name="BAAI/bge-m3",
            model_kwargs={'device': 'cuda'}, # or 'cuda'
            encode_kwargs={'normalize_embeddings': True}
        )

        # 2. Connect to the existing Vector Store
        self.vector_store = Chroma(
            collection_name="research_summaries",
            embedding_function=self.embeddings,
            persist_directory="./data/chroma_db"
        )

        # 3. Connect to MongoDB for "Hydration"
        self.mongo_client = AsyncIOMotorClient(
            os.getenv("MONGO_URI"),
            tlsCAFile=certifi.where()
        )
        self.db = self.mongo_client["research_rag"]
        self.doc_store = self.db["raw_assets"]

    async def get_initial_candidates(self, query: str, top_k: int = 15):
        """Retrieves top_k candidates from ChromaDB."""
        # We use similarity_search to get the Document objects
        results = await asyncio.to_thread(
            self.vector_store.similarity_search, query, k=top_k
        )
        return results

    async def hydrate_assets(self, chunk_ids: list):
        """Fetches the full raw content from MongoDB using chunk_ids."""
        tasks = [self.doc_store.find_one({"chunk_id": cid}) for cid in chunk_ids]
        assets = await asyncio.gather(*tasks)
        return [a for a in assets if a is not None]
