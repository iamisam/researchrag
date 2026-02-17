import os
from dotenv import load_dotenv
import openai
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

load_dotenv()

class MultimodalSummarizer:
    def __init__(self):
        # Text/Table Model: Llama 3.1 via Groq
        self.text_llm = ChatGroq(
            model="llama-3.1-8b-instant",
            temperature=0.5,
            groq_api_key=os.getenv("GROQ_API_KEY")
        )
        
        # Vision Model: GPT-4o-mini via OpenAI
        self.vision_llm = ChatGroq(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            temperature=0.5,
            groq_api_key=os.getenv("GROQ_API_KEY")
        )
        
        self.parser = StrOutputParser()

    async def summarize_tables_batch(self, tables_data: list) -> list:
        """
        Takes a list of dicts: [{'html': '...', 'text': '...'}] 
        Matches the keys from your Unstructured loader.
        """
        prompt_text = """
        You are an assistant tasked with summarizing tables and text.
        Give a concise summary of the table or text.

        Respond only with the summary, no additional comment.
        Do not start your message by saying "Here is a summary" or anything like that.
        Just give the summary as it is.

        Context: {context}\n\nTable HTML: {html}

        """ 
        prompt = ChatPromptTemplate.from_template(prompt_text)
        chain = prompt | self.text_llm | self.parser
        
        # Updated mapping: context now maps to your loader's 'text' key
        batch_inputs = [
            {"context": t['text'], "html": t['html']} 
            for t in tables_data
        ]
        
        return await chain.abatch(batch_inputs, config={"max_concurrency": 3})

    async def summarize_texts_batch(self, texts: list) -> list:
        """
        Takes a list of strings and returns a list of concise summaries.
        """

        prompt_text = """
        You are an assistant tasked with summarizing tables and text.
        Give a concise summary of the table or text.

        Respond only with the summary, no additional comment.
        Do not start your message by saying "Here is a summary" or anything like that.
        Just give the summary as it is.

        Text: {text}
        """ 
        prompt = ChatPromptTemplate.from_template(prompt_text)
        chain = prompt | self.text_llm | self.parser
        
        batch_inputs = [{"text": t} for t in texts]
        return await chain.abatch(batch_inputs, config={"max_concurrency": 5})


    async def _summarize_single_image(self, img: dict) -> str:
        """Summarize a single image by building the message manually."""
        payload = img.get('payload')
        
        # Skip images with no base64 data
        if not payload:
            return "No image data available."
        
        mime_type = img.get('mime_type', 'image/png')
        
        # Build the message directly — ChatPromptTemplate can't interpolate
        # variables inside nested dict values like image_url, so we do it manually
        message = HumanMessage(content=[
            {
                "type": "text",
                "text": (
                    "Describe the image in detail. For context, "
                    "the image is part of a research paper. "
                    "Be specific about graphs, such as bar plots etc."
                )
            },
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:{mime_type};base64,{payload}"
                }
            }
        ])
        
        response = await self.vision_llm.ainvoke([message])
        return self.parser.invoke(response)

    async def summarize_image_batch(self, image_elements: list) -> list:
        """Uses Llama 4 Scout vision to describe images from a research paper."""
        
        # Filter out images with no payload and warn
        valid_images = []
        results = []
        for img in image_elements:
            if img.get('payload'):
                valid_images.append(img)
            else:
                print(f"  ⚠️  Skipping image on page {img.get('page')} — no base64 payload.")
                results.append("No image data available.")

        # Run with concurrency limit via semaphore
        semaphore = asyncio.Semaphore(2)

        async def limited(img):
            async with semaphore:
                return await self._summarize_single_image(img)

        valid_results = await asyncio.gather(*[limited(img) for img in valid_images])
        
        # Merge valid results back in order
        valid_iter = iter(valid_results)
        final = []
        for img in image_elements:
            if img.get('payload'):
                final.append(next(valid_iter))
            else:
                final.append("No image data available.")
        
        return final
