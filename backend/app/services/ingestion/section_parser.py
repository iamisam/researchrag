import pymupdf4llm
import re
from typing import List, Dict

class SectionParser:
    def __init__(self):
        # use Markdown, headers are easy to find with '#'
        self.md_header_pattern = re.compile(r'^(#+)\s+(.*)$')

    def extract_sections(self, pdf_path: str) -> List[Dict]:
        # This one line handles: Tables -> Markdown, Multi-column -> Correct Order
        md_text = pymupdf4llm.to_markdown(pdf_path)
        
        sections = []
        lines = md_text.split('\n')
        current_section = {"header": "Introduction/Abstract", "content": "", "pages": [1]}

        for line in lines:
            match = self.md_header_pattern.match(line)
            if match:
                # If we hit a new header, save the old section and start new
                if current_section["content"].strip():
                    sections.append(current_section)
                

                current_section = {

                    "header": match.group(2).strip(),
                    "content": "",
                    "pages": [] 
                }

            else:
                current_section["content"] += line + "\n"


        sections.append(current_section)
        return sections
