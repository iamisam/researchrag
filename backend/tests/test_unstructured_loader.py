import os
import base64
from PIL import Image
import io
from unstructured.partition.pdf import partition_pdf

def test_unstructured_output(pdf_path: str):
    print(f"Running Unstructured (hi_res) on: {pdf_path}")

    elements = partition_pdf(
        filename=pdf_path,
        strategy="hi_res",
        infer_table_structure=True,
        extract_images_in_pdf=True,
        extract_image_block_to_payload=True, # Encode images as base64
        extract_image_block_types=["Image", "Figure"] # Broad extraction
    )


    text_elements = []
    table_elements = []
    image_elements = []

    for i, el in enumerate(elements):
        category = el.category.lower()
        
        if category == "table":
            table_elements.append({
                "type": "table",
                "html": el.metadata.text_as_html,
                "text": el.text,
                "page": el.metadata.page_number
            })
            
        elif category in ["image", "figure"]:
            image_elements.append({
                "type": category,
                "payload": el.metadata.image_base64,
                "mime_type": el.metadata.image_mime_type,
                "text": el.text, # Caption
                "page": el.metadata.page_number
            })
            
        else:
            text_elements.append({
                "type": category,
                "text": el.text,
                "page": el.metadata.page_number
            })

    print(f"\n Found {len(text_elements)} Text Blocks, {len(table_elements)} Tables, and {len(image_elements)} Images.")
    print("=" * 60)
    
    if table_elements:
        print(f"SAMPLE TABLE (Page {table_elements[0]['page']}):")
        print(table_elements[-1]['html'])
        print("-" * 60)
        

    if image_elements:
        print(f"SAMPLE IMAGE (Page {image_elements[0]['page']}):")
        print(f"Caption: {image_elements[0]['text']}")

        print(f"Payload Preview: {image_elements[0]['payload']}")
        print("-" * 60)
        
if __name__ == "__main__":
    test_unstructured_output("data/sample2.pdf")
