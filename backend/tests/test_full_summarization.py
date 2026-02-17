import asyncio
import os
from pathlib import Path
from app.services.ingestion.unstructured_loader import partition_research_paper
from app.services.ingestion.section_parser import SectionParser
from app.services.ingestion.summarizer import MultimodalSummarizer

async def test_full_pipeline():
    # 1. Extraction
    current_dir = Path(__file__).parent
    pdf_path = current_dir.parent / "data" / "sample2.pdf"
    if not pdf_path.exists():
            print(f"❌ Still can't find it at: {pdf_path.absolute()}")
            return

    print("--- 🚀 Initializing Full Integration Test (Limited) ---")
    text_raw, tables_raw, images_raw = partition_research_paper(pdf_path)
    
    # 2. Refinement (Patching headers)
    refiner = SectionParser()
    text_refined = refiner.refine_elements(text_raw)
    
    # 3. Summarization (Phase 3)
    summarizer = MultimodalSummarizer()
    
    # Slicing to save on API credits/tier
    text_sample = [el['text'] for el in text_refined[:2]]
    table_sample = tables_raw[:2]
    image_sample = images_raw[:2]

    print(f"📡 Sending {len(text_sample)} texts and {len(table_sample)} tables to Groq...")
    print(f"👁️ Sending {len(image_sample)} images to GPT-4o-mini...")

    # Run batches
    results = await asyncio.gather(
        summarizer.summarize_texts_batch(text_sample),
        summarizer.summarize_tables_batch(table_sample),
        summarizer.summarize_image_batch(image_sample)
    )

    text_sums, table_sums, image_sums = results

    # 4. Validation Output
    print("\n--- ✅ TEST RESULTS ---")
    for i, s in enumerate(text_sums):
        print(f"Text Summary {i+1}: {s}...")
        
    for i, s in enumerate(table_sums):
        print(f"Table Summary {i+1}: {s}...")
        
    for i, s in enumerate(image_sums):
        print(f"Image Summary {i+1}: {s}...")

if __name__ == "__main__":
    asyncio.run(test_full_pipeline())
