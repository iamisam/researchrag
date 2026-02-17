import asyncio
import os
from dotenv import load_dotenv

from app.services.ingestion.unstructured_loader import partition_research_paper

from app.services.ingestion.section_parser import SectionParser
from app.services.ingestion.summarizer import MultimodalSummarizer
from app.services.rag.coordinator import RAGCoordinator

load_dotenv()



async def run_test():
    coordinator = RAGCoordinator()
    test_pdf = "./data/samples/sample2.pdf"

    if not os.path.exists(test_pdf):
        print(f"❌ Error: {test_pdf} not found. Add a PDF to your data/samples/ folder.")
        return


    with open(test_pdf, "rb") as f:
        pdf_bytes = f.read()

    print("🚀 Running Limited Integration Test...")

    async def limited_pipeline_wrapper(file_bytes: bytes):
        """
        Test version of the pipeline that limits Groq API calls.
        """
        # Phase 1: Extraction
        text_elements, table_elements, image_elements = partition_research_paper(
            file_bytes, paper_name="test_run"
        )


        # Phase 2: Refinement (text only)
        parser = SectionParser()
        refined_text = parser.refine_elements(text_elements)


        refined_data = {

            'text': refined_text,
            'tables': table_elements,

            'images': image_elements,
        }

        # --- LIMIT DATA TO SAVE RATE LIMITS ---
        test_data = {
            'text': refined_data['text'][:2],    # First 2 text blocks
            'tables': refined_data['tables'][:1], # First 1 table
            'images': refined_data['images'][:1]  # First 1 image
        }

        print(f"🔬 Testing with: {len(test_data['text'])} texts, "
              f"{len(test_data['tables'])} tables, {len(test_data['images'])} images.")

        # Phase 3: Summarization
        summarizer = MultimodalSummarizer()

        summaries = await asyncio.gather(
            summarizer.summarize_texts_batch(test_data['text']),
            summarizer.summarize_tables_batch(test_data['tables']),
            summarizer.summarize_image_batch(test_data['images'])

        )

        return {
            'text': test_data['text'],
            'tables': test_data['tables'],
            'images': test_data['images'],
            'summaries': {
                'text': summaries[0],
                'table': summaries[1],
                'image': summaries[2]
            }
        }

    file_hash = await coordinator.process_new_paper(
        file_name="test_run.pdf",
        file_bytes=pdf_bytes,
        processing_func=limited_pipeline_wrapper
    )

    print(f"✅ Test Complete! New File Hash: {file_hash}")
    print("👉 Check MongoDB (Collection: 'raw_assets') and ChromaDB folder for data.")


if __name__ == "__main__":
    asyncio.run(run_test())
