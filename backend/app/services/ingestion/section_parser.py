import re
from typing import List, Dict

class SectionParser:
    def __init__(self):
        # Professional Regex to catch hierarchical subheadings (e.g., 3.1, 4.2.1)
        self.header_pattern = re.compile(
            r'((?:\d+(?:\.\d+)+\.?\s+)[A-Z][a-zA-Z\s\&\-]+)',
            re.MULTILINE
        )

    def refine_elements(self, elements: List[Dict]) -> List[Dict]:
        refined = []
        for el in elements:
            # We target narrative text where Unstructured often lumps subheaders in
            if el['type'] == 'narrative_text':
                text = el['text']
                matches = list(self.header_pattern.finditer(text))
                
                if matches:
                    refined.extend(self._split_block(el, matches))
                else:
                    refined.append(el)
            else:
                refined.append(el)
        return refined

    def _split_block(self, original_el: Dict, matches: list) -> List[Dict]:
        new_elements = []
        text = original_el['text']
        last_idx = 0
        page_num = original_el.get('page')

        for match in matches:
            # 1. Extract text BEFORE the header
            pre_text = text[last_idx:match.start()].strip()
            if pre_text:
                new_elements.append({
                    "type": "narrative_text",
                    "text": pre_text,
                    "page": page_num
                })
            
            # 2. Extract the HEADER itself
            header_text = match.group(1).strip()
            new_elements.append({
                "type": "subheading",
                "text": header_text,
                "page": page_num
            })
            
            last_idx = match.end()

        # 3. Extract any remaining text AFTER the last header
        post_text = text[last_idx:].strip()
        if post_text:
            new_elements.append({
                "type": "narrative_text",
                "text": post_text,
                "page": page_num
            })

        return new_elements
