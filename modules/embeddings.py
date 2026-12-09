
import os

from langchain_google_genai import GoogleGenerativeAIEmbeddings

embeddings = GoogleGenerativeAIEmbeddings(
    model=os.getenv(
        "GEMINI_EMBEDDING_MODEL",
        "gemini-embedding-001"
    ),
    google_api_key=os.getenv("GOOGLE_API_KEY")
)
