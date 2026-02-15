import os
import sys

# Add the 'backend' directory to the path so we can import our service
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


from app.services.ingestion.section_parser import SectionParser


def run_full_section_test(file_name: str):

    data_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data", file_name))
    
    if not os.path.exists(data_path):
        print(f"❌ Error: PDF not found at {data_path}")
        return

    print(f"🔍 Analyzing FULL SECTION CONTENT: {file_name}")
    parser = SectionParser()
    
    # Execute the parse_file (PDF -> MD -> Sections)
    sections = parser.parse_file(data_path)

    print(f"\n✅ Total Sections Found: {len(sections)}")
    print("=" * 80)
    
    output_path = os.path.join(os.path.dirname(__file__), "parser_output_check.md")
    
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f"# Parser Output Check: {file_name}\n\n")
        
        for i, s in enumerate(sections):
            header = s['header'].strip()
            content = s['content'].strip()
            
            # Write structured Markdown
            f.write(f"## Section {i+1}: {header}\n\n")
            f.write(f"{content}\n\n")
            f.write("---\n\n") # Separator between sections

    print(f"✅ Full Markdown saved to: {output_path}")
    print("👉 Open this file in a Markdown viewer (VS Code, Obsidian, etc.) to verify tables.")

if __name__ == "__main__":
    # Point this to your ResNet paper (sample2.pdf)
    run_full_section_test("sample2.pdf")
