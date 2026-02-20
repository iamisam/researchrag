import os
from langchain_core.output_parsers import StrOutputParser
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

class ResponseGenerator:
    def __init__(self):
        self.llm = ChatGroq(
            model="llama-3.1-8b-instant",
            groq_api_key=os.getenv("GROQ_API_KEY"),
            temperature=0.1
        )
        self.parser = StrOutputParser()

    def generate_answer(self, query: str, context_assets: list):
        """
        Constructs a multimodal prompt and generates the final response.
        context_assets: List of raw assets from MongoDB.
        """
        context_str = ""
        sources = []

        for asset in context_assets:
            c_type = asset['type']
            content = asset.get('raw_content', '')

            page_num = '?'
            
            if isinstance(content, dict):
                page_num = content.get('page', '?')

                        # Format based on type
            if c_type == 'table':
                if isinstance(content, dict):
                    context_str += f"\n[TABLE DATA (HTML)]:\n{content.get('html', content.get('text', ''))}\n"
                    page_num = content.get('page', '?')
                else:
                    context_str += f"\n[TABLE DATA]:\n{content}\n"
            elif c_type == 'image':
                context_str += f"\n[IMAGE ANALYSIS]:\n{asset.get('summary', '')}\n"
                if isinstance(content, dict):
                    page_num = content.get('page', '?')
            else:
                if isinstance(content, dict):
                    context_str += f"\n[TEXT]:\n{content.get('text', content)}\n"
                    page_num = content.get('page', '?')
                else:
                    context_str += f"\n[TEXT]:\n{content}\n"
            
            file_name = asset.get('file_name', 'Unknown')
            sources.append(f"File: {file_name}, Page: {page_num}")

        prompt = f"""
        Answer the following question using the provided context. 
        If the answer isn't in the context, say you don't know. 
        Do not start your answer with 'Here is a summary' or anything like that.
        
        Context:
        {context_str}
        
        Question: {query}
        """
        
        response = self.llm.invoke(prompt)
        return {"answer": response.content, "sources": list(set(sources))}
