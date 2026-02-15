import re
from typing import List, Dict
import pymupdf

import pymupdf4llm
import pymupdf.layout


class SectionParser:
    def __init__(self):
        # Professional Academic Regex:
        # 1. Catch Markdown headers: ^#+
        # 2. Catch Numbered/Sub-numbered: **3.1. Header** or **4. Experiments**
        # 3. Catch Appendix: **A. Header**
        # 4. Catch Standard: **References** or **Abstract**
        self.header_pattern = re.compile(
            r'^(?:#+\s+|\*\*)'                      # Start with # or **
            r'('                                    # Start capture group
            r'(?:[A-Z]\.\s+)?'                      # Optional Appendix 'A. '
            r'(?:\d+(?:\.\d+)*\.?\s+)?'             # Optional Numbering '3.4. '
            r'[A-Z][a-zA-Z\s\&\-]+'                 # The Header Text
            r')'                                    # End capture group
            r'(?:\*\*)?$',                          # Optional closing **
            re.MULTILINE
        )

    def parse_file(self, pdf_path: str) -> List[Dict]:
        doc = pymupdf.open(pdf_path)
        md_text = pymupdf4llm.to_markdown(pdf_path)
        return self._split_into_sections(md_text)

    def _split_into_sections(self, md_text: str) -> List[Dict]:
        sections = []
        matches = list(self.header_pattern.finditer(md_text))
        
        if not matches:
            return [{"header": "Full Document", "content": md_text}]

        for i in range(len(matches)):
            header_name = matches[i].group(1).strip()

            start_content = matches[i].end()
            end_content = matches[i+1].start() if i+1 < len(matches) else len(md_text)
            
            content = md_text[start_content:end_content].strip()
            if content:
                sections.append({"header": header_name, "content": content})
            
        return sections
