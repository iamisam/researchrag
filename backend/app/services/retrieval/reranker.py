from flashrank import Ranker, RerankRequest

class RerankService:
    def __init__(self):
        # FlashRank -> lightweight and fast for CPU
        self.ranker = Ranker(model_name="ms-marco-MiniLM-L-12-v2", cache_dir="./data/flashrank_cache")

    def rerank(self, query: str, candidates: list, top_n: int = 5):
        """
        Re-scores candidates based on actual relevance to the query.
        candidates: List of Chroma Document objects.
        """
        # Prepare data for FlashRank
        passages = [
            {"id": doc.metadata.get("chunk_id"),
             "text": doc.page_content,
             "meta": doc.metadata}
            for doc in candidates
        ]

        rerank_request = RerankRequest(query=query, passages=passages)
        results = self.ranker.rerank(rerank_request)

        # Return the top_n metadata/ids for hydration
        return results[:top_n]
