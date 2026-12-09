
import os
import hashlib
from io import BytesIO
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from pypdf import PdfReader

load_dotenv()

from main import (
    process_document,
    summarize_document,
    ask_document
)


# ---------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------

st.set_page_config(
    page_title="AI Text Summarizer | AI Excellence Academy",
    page_icon="📝",
    layout="wide"
)

# Logo path
BASE_DIR = Path(__file__).resolve().parent
LOGO_PATH = BASE_DIR / "assets" / "ai_excellence_academy.png"


# ---------------------------------------
# HEADER / BRANDING
# ---------------------------------------

header_col1, header_col2 = st.columns([1, 5])

with header_col1:
    if LOGO_PATH.exists():
        st.image(str(LOGO_PATH), width=150)
    else:
        st.warning("Academy logo not found.")

with header_col2:
    st.title("AI Text Summarizer")
    st.markdown(
        "**Built by AI EXCELLENCE ACADEMY**"
    )

st.divider()


# ---------------------------------------
# SESSION STATE
# ---------------------------------------

if "summary" not in st.session_state:
    st.session_state.summary = None

if "vector_store" not in st.session_state:
    st.session_state.vector_store = None

if "chunks" not in st.session_state:
    st.session_state.chunks = []

if "document_hash" not in st.session_state:
    st.session_state.document_hash = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# ---------------------------------------
# HELPER FUNCTIONS
# ---------------------------------------

def extract_text_from_pdf(file_bytes):
    reader = PdfReader(BytesIO(file_bytes))

    pages = []

    for page in reader.pages:
        page_text = page.extract_text() or ""

        if page_text.strip():
            pages.append(page_text)

    return "\n\n".join(pages)


def extract_document_text(uploaded_file):
    file_bytes = uploaded_file.getvalue()

    if uploaded_file.name.lower().endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)

    if uploaded_file.name.lower().endswith(".txt"):
        return file_bytes.decode("utf-8", errors="replace")

    raise ValueError("Unsupported file format. Upload a PDF or TXT file.")


def get_document_hash(text):
    return hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()


# ---------------------------------------
# SIDEBAR
# ---------------------------------------

with st.sidebar:

    # Academy Logo
    if LOGO_PATH.exists():
        st.image(str(LOGO_PATH), use_container_width=True)

    st.divider()

    st.header("⚙️ Settings")

    summary_length = st.selectbox(
        "Summary Length",
        ["Short", "Medium", "Detailed"],
        index=1
    )

    st.divider()

    if st.button("🗑️ Clear Session", use_container_width=True):
        st.session_state.summary = None
        st.session_state.vector_store = None
        st.session_state.chunks = []
        st.session_state.document_hash = None
        st.session_state.chat_history = []

        st.rerun()


# ---------------------------------------
# DOCUMENT INPUT
# ---------------------------------------

st.header("1. Upload or Paste Your Document")

uploaded_file = st.file_uploader(
    "Upload a PDF or TXT file",
    type=["pdf", "txt"]
)

st.markdown("**Or paste your text below:**")

pasted_text = st.text_area(
    "Document Content",
    height=220,
    placeholder="Paste your document content here..."
)


# ---------------------------------------
# GET DOCUMENT TEXT
# ---------------------------------------

document_text = ""
document_name = ""

if pasted_text.strip():
    document_text = pasted_text.strip()
    document_name = "Pasted Text"

elif uploaded_file is not None:
    try:
        document_text = extract_document_text(uploaded_file)
        document_name = uploaded_file.name

    except Exception as error:
        st.error(f"Could not read the uploaded file: {error}")


# ---------------------------------------
# DOCUMENT PROCESSING
# ---------------------------------------

st.divider()

if st.button(
    "🚀 Generate Summary",
    type="primary",
    use_container_width=True,
    disabled=not bool(document_text.strip())
):

    try:
        with st.spinner("Processing document and generating summary..."):

            # Split document and generate vector embeddings.
            chunks, vector_store = process_document(document_text)

            # Generate final summary.
            summary = summarize_document(
                chunks,
                summary_length
            )

            # Save results in Streamlit session.
            st.session_state.summary = summary
            st.session_state.chunks = chunks
            st.session_state.vector_store = vector_store
            st.session_state.document_hash = get_document_hash(
                document_text
            )
            st.session_state.chat_history = []

            st.success("Summary generated successfully!")

    except Exception as error:
        st.error(f"An error occurred: {error}")


# ---------------------------------------
# SUMMARY OUTPUT
# ---------------------------------------

current_hash = (
    get_document_hash(document_text)
    if document_text.strip()
    else None
)

document_is_processed = (
    st.session_state.document_hash is not None
    and st.session_state.document_hash == current_hash
)

if st.session_state.summary and document_is_processed:

    st.divider()

    st.header("2. Generated Summary")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Total Chunks",
            len(st.session_state.chunks)
        )

    with col2:
        st.metric(
            "Summary Words",
            len(st.session_state.summary.split())
        )

    st.markdown("### Summary")

    st.write(st.session_state.summary)

    st.download_button(
        label="⬇️ Download Summary",
        data=st.session_state.summary,
        file_name="ai_generated_summary.txt",
        mime="text/plain",
        use_container_width=True
    )

elif st.session_state.summary and not document_is_processed:
    st.warning(
        "The document has changed. Generate a new summary "
        "before asking questions about it."
    )


# ---------------------------------------
# DOCUMENT QUESTION ANSWERING
# ---------------------------------------

if document_is_processed and st.session_state.vector_store:

    st.divider()

    st.header("3. Ask Questions About Your Document")

    question = st.text_input(
        "Enter your question",
        placeholder="Example: What are the main points of this document?"
    )

    if st.button("💬 Ask Question", use_container_width=True):

        if not question.strip():
            st.warning("Please enter a question.")

        else:
            try:
                with st.spinner("Finding relevant information..."):

                    answer = ask_document(
                        st.session_state.vector_store,
                        question
                    )

                    st.session_state.chat_history.append({
                        "question": question,
                        "answer": answer
                    })

            except Exception as error:
                st.error(f"Could not answer the question: {error}")


    # Display conversation history.
    if st.session_state.chat_history:

        st.subheader("Conversation")

        for index, chat in enumerate(
            st.session_state.chat_history,
            start=1
        ):

            with st.chat_message("user"):
                st.write(chat["question"])

            with st.chat_message("assistant"):
                st.write(chat["answer"])


# ---------------------------------------
# FOOTER
# ---------------------------------------

st.divider()

st.markdown(
    "<div style='text-align: center; color: gray;'>"
    "AI Text Summarizer | Built by "
    "<strong>AI EXCELLENCE ACADEMY</strong>"
    "</div>",
    unsafe_allow_html=True
)
