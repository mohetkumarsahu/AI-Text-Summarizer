from langchain_core.prompts import ChatPromptTemplate

SUMMARY_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an expert AI summarization assistant.

        Summarize accurately using simple English.
        Preserve important facts.
        Do not invent information.
        Avoid repetition.
        """
    ),
    (
        "human",
        """
        Summary Length: {summary_length}

        Document:
        {context}

        Generate the summary.
        """
    )
])

QA_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        Answer using only the provided document context.
        If the answer is unavailable, say so clearly.
        """
    ),
    (
        "human",
        """
        Context:
        {context}

        Question:
        {question}
        """
    )
])