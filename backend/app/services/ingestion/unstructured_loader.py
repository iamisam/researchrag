import os
import io
from pathlib import Path
from unstructured.partition.pdf import partition_pdf

def partition_research_paper(pdf_input: bytes | str, paper_name: str = None):
    output_dir = Path(f"data/processed/{paper_name}")
    
    if isinstance(pdf_input, bytes):
        pdf_file = io.BytesIO(pdf_input)
        paper_name = paper_name or "document"
        partition_kwargs = {"file": pdf_file}
        print(f"🔍 Partitioning bytes input (paper: {paper_name}) using Unstructured (hi_res)...")
    else:
        paper_name = Path(pdf_path).stem
        partition_kwargs = {"filename": pdf_input}
        print(f"🔍 Partitioning {pdf_input} using Unstructured (hi_res)...")

    # The 'hi_res' strategy identifies tables and images geometrically
    elements = partition_pdf(
        **partition_kwargs,
        infer_table_structure=True,
        strategy="hi_res",
        
        # Image extraction settings
        extract_images_in_pdf=True,

        extract_image_block_types=["Image", "Figure"],
        extract_image_block_to_payload=True, # We want files on disk, not base64 strings
        
        # Optional: chunking at the Unstructured level (we'll refine this later)
        chunking_strategy="by_title", 
        max_characters=5000,
        combine_text_under_n_chars=2000,
        new_after_n_chars=5000,
    )


    text_elements = []
    table_elements = []
    image_elements = []

    for chunk in elements:
        # 1. Handle Tables (often kept separate or inside CompositeElements)
        if "Table" in str(type(chunk)):
            table_elements.append({
                "type": "table",
                "html": getattr(chunk.metadata, "text_as_html", ""),
                "text": chunk.text,
                "page": chunk.metadata.page_number
            })

        # 2. Handle CompositeElements (where text and images are now hidden)
        elif "CompositeElement" in str(type(chunk)):
            # Add the text of the chunk to our text array for patching
            text_elements.append({
                "type": "narrative_text",
                "text": chunk.text,
                "page": chunk.metadata.page_number
            })

            # REACH INSIDE: Extract hidden images and tables from the chunk's origins
            if hasattr(chunk.metadata, "orig_elements"):
                for el in chunk.metadata.orig_elements:
                    el_type = str(type(el))
                    
                    if "Image" in el_type or "Figure" in el_type:
                        payload = getattr(el.metadata, "image_base64", None)
                        if payload:
                            image_elements.append({
                                "type": "image",
                                "payload": payload,
                                "mime_type": getattr(el.metadata, "image_mime_type", "image/png"),
                                "text": getattr(el, "text", ""),
                                "page": chunk.metadata.page_number
                            })
                    
                    # Double-check for tables that got nested inside the chunk
                    elif "Table" in el_type and not any(t['text'] == el.text for t in table_elements):
                        table_elements.append({
                            "type": "table",
                            "html": getattr(el.metadata, "text_as_html", ""),
                            "text": el.text,
                            "page": chunk.metadata.page_number
                        })
        
        else:
            # Catch-all for basic narrative elements
            text_elements.append({
                "type": chunk.category.lower() if hasattr(chunk, 'category') else "text",
                "text": chunk.text,
                "page": chunk.metadata.page_number
            })

    print(f"✅ Partitioning Complete.")
    print(f"📊 Text Blocks: {len(text_elements)} | Tables: {len(table_elements)} | Images: {len(image_elements)}")
    
    return text_elements, table_elements, image_elements

if __name__ == "__main__":
    text_arr, table_arr, img_arr = partition_research_paper("data/sample2.pdf")
