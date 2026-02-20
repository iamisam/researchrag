import asyncio
from app.services.retrieval.search_engine import SearchEngine
from app.services.retrieval.reranker import RerankService
from app.services.generation.response_gen import ResponseGenerator

class QueryPipeline:
    def __init__(self):
        # Initialize the trio of services once to save memory/load time
        self.searcher = SearchEngine()
        self.reranker = RerankService()
        self.generator = ResponseGenerator()

    async def execute(self, query_str: str, top_k: int = 20, top_n: int = 5):
        """
        The dynamic core. Call this with any string to get a full RAG response.
        """
        if not query_str.strip():
            return {"error": "Query string cannot be empty."}

        print(f"\n🔍 Processing: '{query_str}'")

        # 1. Broad Retrieval (ChromaDB)
        candidates = await self.searcher.get_initial_candidates(query_str, top_k=top_k)
        
        # 2. Precision Reranking (FlashRank)
        top_results = self.reranker.rerank(query_str, candidates, top_n=top_n)
        
        # 3. Data Hydration (MongoDB)
        chunk_ids = [res['id'] for res in top_results]
        assets = await self.searcher.hydrate_assets(chunk_ids)
        
        # 4. Multimodal Generation (Groq)
        output = self.generator.generate_answer(query_str, assets)
        
        return output

async def test_runner():
    """Simple test script to verify the dynamic pipeline."""
    pipeline = QueryPipeline()
    
    # You can change these questions to test different papers/assets
    test_queries = [
        "What are the key performance metrics in the results table?",
        "Does the paper mention any specific hardware used for training?",
        "Summarize the main conclusion from the data provided."
    ]

    for q in test_queries:
        result = await pipeline.execute(q)
        print(f"\n🤖 AI Answer: {result['answer']}")
        print(f"📚 Sources: {', '.join(result['sources'])}")
        print("-" * 50)

if __name__ == "__main__":
    asyncio.run(test_runner())
