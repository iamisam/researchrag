import os
import json
from app.services.ingestion.unstructured_loader import partition_research_paper

from app.services.ingestion.section_parser import SectionParser


def run_integration_test(pdf_path: str):
    print(f"--- 🚀 Starting Ingestion Integration Test: {os.path.basename(pdf_path)} ---")

    # 1. Extraction Phase (Unstructured)
    # Returns: text_arr (List[Dict]), table_arr, image_arr
    text_arr, table_arr, image_arr = partition_research_paper(pdf_path)
    
    initial_text_count = len(text_arr)
    print(f"📦 Unstructured Output: {initial_text_count} text blocks found.")

    # 2. Refinement Phase (SectionParser Patching)
    parser = SectionParser()
    refined_text_arr = parser.refine_elements(text_arr)
    
    refined_text_count = len(refined_text_arr)
    print(f"🛠️ Refinement Complete: {refined_text_count} text blocks after patching.")

    print(f"📈 Net Gain: +{refined_text_count - initial_text_count} new subheadings identified.")

    # 3. Validation: Print a sample of the patched elements
    print("\n--- 🔍 Detailed Sample of Refined Elements ---")
    # We look for the 'subheading' type we created in the _split_block logic
    subheadings = [el for el in refined_text_arr if el['type'] == 'subheading']
    
    if subheadings:
        print(f"✅ Successfully identified {len(subheadings)} subheadings. Examples:")
        for i, sub in enumerate(subheadings[:5]):
            print(f"  {i+1}. [Page {sub['page']}] {sub['text']}")
    else:
        print("⚠️ No subheadings found. Check if your sample PDF has decimal numbering (3.1, etc.)")

    # 4. Multimodal Check
    print(f"\n🖼️ Multimodal Assets Ready for Phase 3:")
    print(f"  - Tables: {len(table_arr)} (HTML strings extracted)")
    print(f"  - Images: {len(image_arr)} (Base64 payloads ready)")

if __name__ == "__main__":
    # Ensure you have a sample paper in the data directory
    sample_pdf = "data/sample2.pdf"
    if os.path.exists(sample_pdf):
        run_integration_test(sample_pdf)
    else:
        print(f"❌ Error: {sample_pdf} not found. Please place a research paper there.")
