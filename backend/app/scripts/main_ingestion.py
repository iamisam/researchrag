import asyncio
import os
from dotenv import load_dotenv

from app.services.ingestion.unstructured_loader import partition_research_paper
from app.services.ingestion.section_parser import SectionParser
from app.services.ingestion.summarizer import MultimodalSummarizer
from app.services.rag.coordinator import RAGCoordinator

# Load environment variables (MONGO_URI, GROQ_API_KEY, etc.)
load_dotenv()


async def main():
    coordinator = RAGCoordinator()
    
    # Define your source directory
    pdf_dir = "./data/samples/" 
    
    for filename in os.listdir(pdf_dir):
        if filename.endswith(".pdf"):
            file_path = os.path.join(pdf_dir, filename)
            
            with open(file_path, "rb") as f:
                pdf_bytes = f.read()
            
            print(f"🚀 Starting processing for: {filename}")

            


            async def research_pipeline_wrapper(file_bytes: bytes, _filename=filename):
                """
                Callback function that connects Phases 1, 2, and 3.
                """
                # Phase 1: Extraction
                text_elements, table_elements, image_elements = partition_research_paper(file_bytes, paper_name=_filename)
                
                # Phase 2: Refinement
                parser = SectionParser()
                refined_text = parser.refine_elements(text_elements) 

                refined_data = {
                    'text': refined_text,
                    'tables': table_elements,
                    'images': image_elements,
                }
                
                # Phase 3: Multimodal Summarization (Groq)
                summarizer = MultimodalSummarizer()
                
                # Run summarizations in parallel batches
                text_task = await summarizer.summarize_texts_batch(refined_data['text'])
                await asyncio.sleep(2)
                table_task = await summarizer.summarize_tables_batch(refined_data['tables'])
                await asyncio.sleep(2)
                image_task = await summarizer.summarize_image_batch(refined_data['images'])
                await asyncio.sleep(2)
                
                return {
                    'text': refined_data['text'],
                    'tables': refined_data['tables'],
                    'images': refined_data['images'],
                    'summaries': {
                        'text': text_task,
                        'table': table_task,
                        'image': image_task
                    }
                }

            # Phase 4: Coordination & Storage
            # This handles Hash Check -> Pipeline -> Double-Write
            file_hash = await coordinator.process_new_paper(
                file_name=filename,
                file_bytes=pdf_bytes,
                processing_func=research_pipeline_wrapper
            )
            
            print(f"🏁 Finished {filename}. Hash: {file_hash}")

if __name__ == "__main__":
    asyncio.run(main())
