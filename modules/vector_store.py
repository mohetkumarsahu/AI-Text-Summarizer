from langchain_chroma import Chroma

from modules.embeddings import embeddings

def create_vector_store(chunks):

    vector_store = Chroma.from_texts(
        texts=chunks,
        embedding=embeddings,
        collection_name="text_summarizer",
        persist_directory="./data/chroma"
    )

    return vector_store