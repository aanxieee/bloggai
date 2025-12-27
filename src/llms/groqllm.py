from langchain_groq import ChatGroq
import os 
from dotenv import load_dotenv

class GroqLLM:
    def __init__(self):
        load_dotenv()


    def get_llm(self):
        try:
            self.groq_api_key = os.getenv("GROQ_API_KEY")
            if not self.groq_api_key:
                raise ValueError("GROQ_API_KEY is not set")

            llm = ChatGroq(api_key=self.groq_api_key, model="llama-3.1-8b-instant")
            return llm
        except Exception as e:
            raise ValueError(f"Failed to initialize Groq LLM: {e}") from e