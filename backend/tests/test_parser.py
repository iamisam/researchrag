import os
import sys
import pymupdf4llm
import pymupdf.layout

# Add 'backend' to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

def test_markdown_extraction(file_name: str):

    data_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", file_name))
    
    if not os.path.exists(data_path):
        print(f"❌ Error: File not found at {data_path}")
        return

    doc = pymupdf.open(data_path)

    print(f"🚀 Running Layout-Aware Extraction on: {file_name}")
    # This is the "Magic" line that handles columns and tables
    md_text = pymupdf4llm.to_markdown(data_path)

    print("\n--- EXTRACTED MARKDOWN SNIPPET ---")

    # Let's print the first 1000 characters to see headers and tables
    print(md_text)
    print("\n--- END SNIPPET ---")


    # Save it to a file so you can inspect the whole thing
    output_path = data_path.replace(".pdf", ".md")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(md_text)
    print(f"\n✅ Full Markdown saved to: {output_path}")


if __name__ == "__main__":
    test_markdown_extraction("sample1.pdf")
