import asyncio
import os
from app.services.rag.coordinator import RAGCoordinator
from app.services.ingestion.unstructured_loader import partition_research_paper
from app.services.ingestion.section_parser import SectionParser
from app.services.ingestion.summarizer import MultimodalSummarizer
from app.scripts.query_pipeline import QueryPipeline

async def full_ingestion_pipeline(file_bytes: bytes, filename: str):
    """
    Orchestrates Phase 1-3 with strict rate limiting for Groq.
    """
    # 1. Extraction & Refinement (Local)
    text_els, table_els, image_els = partition_research_paper(file_bytes, paper_name=filename)
    parser = SectionParser()
    refined_text = parser.refine_elements(text_els)
    
    # 2. Throttled Summarization (Groq) - Process in chunks to avoid rate limits
    summarizer = MultimodalSummarizer()
    
    # Process texts in smaller chunks
    text_sums = []
    chunk_size = 3
    for i in range(0, len(refined_text), chunk_size):
        chunk = refined_text[i:i+chunk_size]
        print(f"⏳ Summarizing Texts chunk {i//chunk_size + 1}/{(len(refined_text)-1)//chunk_size + 1}...")
        chunk_sums = await summarizer.summarize_texts_batch(chunk)
        text_sums.extend(chunk_sums)
        if i + chunk_size < len(refined_text):  # Don't sleep after last chunk
            await asyncio.sleep(15)
    
    # Process tables in smaller chunks
    table_sums = []
    chunk_size = 2
    for i in range(0, len(table_els), chunk_size):
        chunk = table_els[i:i+chunk_size]
        print(f"⏳ Summarizing Tables chunk {i//chunk_size + 1}/{(len(table_els)-1)//chunk_size + 1}...")
        chunk_sums = await summarizer.summarize_tables_batch(chunk)
        table_sums.extend(chunk_sums)
        if i + chunk_size < len(table_els):
            await asyncio.sleep(15)
    
    print(f"⏳ Summarizing Images (Semaphore 2)...")
    image_sums = await summarizer.summarize_image_batch(image_els)

    return {
        'text': refined_text, 'tables': table_els, 'images': image_els,
        'summaries': {'text': text_sums, 'table': table_sums, 'image': image_sums}
    }

async def run_system():
    # --- STEP 1: INGESTION ---
    coordinator = RAGCoordinator()
    pdf_path = "./data/samples/sample2.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"❌ Error: {pdf_path} not found.")
        return

    with open(pdf_path, "rb") as f:
        pdf_bytes = f.read()

    print(f"🚀 Starting Full Ingestion for {pdf_path}...")
    
    # process_new_paper handles hashing and double-write
    file_hash = await coordinator.process_new_paper(
        file_name="sample2.pdf",
        file_bytes=pdf_bytes,
        processing_func=lambda b: full_ingestion_pipeline(b, "sample2.pdf")
    )

    # --- STEP 2: QUERYING ---
    print("\n" + "="*50)
    print("🔎 INGESTION COMPLETE. STARTING QUERY TEST.")
    print("="*50)
    
    query_engine = QueryPipeline()
    test_queries = [
        "What datasets did they try the object detection baseline results on and using which approach?",
        "How has the method worked on the COCO dataset"
    ]

    for q in test_queries:
        result = await query_engine.execute(q)
        print(f"\n🤖 Question: {q}")
        print(f"💡 Answer: {result['answer']}")
        print(f"📚 Sources: {', '.join(result['sources'])}")

if __name__ == "__main__":
    asyncio.run(run_system())
