
import os
import uuid

from dotenv import load_dotenv

load_dotenv()

from langchain_chroma import Chroma

from modules.tokenizer import split_text
from modules.embeddings import embeddings
from modules.summarizer import generate_summary, answer_question
from modules.rag_pipeline import retrieve_context


def process_document(text):
    """
    Split document into chunks and create a Chroma vector store.
    Each document gets its own collection to avoid mixing documents.
    """

    if not text or not text.strip():
        raise ValueError("Document text is empty.")

    chunks = split_text(text)

    if not chunks:
        raise ValueError("No text chunks could be created.")

    collection_name = f"summarizer_{uuid.uuid4().hex[:16]}"

    vector_store = Chroma.from_texts(
        texts=chunks,
        embedding=embeddings,
        collection_name=collection_name,
        persist_directory="./data/chroma"
    )

    return chunks, vector_store


def summarize_document(chunks, summary_length):
    """
    Summarize each chunk, then combine the chunk summaries
    into one final summary.
    """

    if not chunks:
        raise ValueError("No document chunks were provided.")

    # If the document has only one chunk, summarize it directly.
    if len(chunks) == 1:
        return generate_summary(chunks[0], summary_length)

    # Summarize individual chunks.
    chunk_summaries = []

    for index, chunk in enumerate(chunks, start=1):
        print(f"Summarizing chunk {index}/{len(chunks)}...")

        chunk_summary = generate_summary(
            chunk,
            "Brief"
        )

        chunk_summaries.append(chunk_summary)

    # Combine individual summaries into the final summary.
    combined_summaries = "\n\n".join(chunk_summaries)

    final_summary = generate_summary(
        combined_summaries,
        summary_length
    )

    return final_summary


def ask_document(vector_store, question):
    """
    Retrieve relevant document chunks and answer the question.
    """

    if not question or not question.strip():
        raise ValueError("Please enter a question.")

    context, results = retrieve_context(
        vector_store,
        question
    )

    if not context.strip():
        return "I could not find relevant information in the document."

    answer = answer_question(
        context,
        question
    )

    return answer


def run_summarizer(text, summary_length="Medium"):
    """
    Complete document processing and summarization pipeline.
    """

    chunks, vector_store = process_document(text)

    summary = summarize_document(
        chunks,
        summary_length
    )

    return {
        "summary": summary,
        "chunks": chunks,
        "vector_store": vector_store,
        "total_chunks": len(chunks)
    }


if __name__ == "__main__":
    sample_text = """
    Artificial Intelligence is a branch of computer science
    that focuses on creating systems capable of performing
    tasks that normally require human intelligence.

    Machine Learning is a subset of Artificial Intelligence.
    It allows computers to learn patterns from data and
    improve their performance without being explicitly
    programmed for every task.

    Deep Learning is a subset of Machine Learning that uses
    neural networks with multiple layers to learn complex
    patterns from large amounts of data.
    """

    try:
        result = run_summarizer(
            sample_text,
            summary_length="Medium"
        )

        print("\n========== SUMMARY ==========\n")
        print(result["summary"])

        print("\nTotal chunks:", result["total_chunks"])

        question = "What is Deep Learning?"

        print("\n========== DOCUMENT Q&A ==========\n")
        print(ask_document(result["vector_store"], question))

    except Exception as error:
        print(f"Error: {error}")
