
import os

from langchain_google_genai import ChatGoogleGenerativeAI

from modules.prompt_template import SUMMARY_PROMPT, QA_PROMPT


llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
    google_api_key=os.getenv("GOOGLE_API_KEY")
)


def extract_response_text(response):
    """
    Convert Gemini response content into a plain string.
    Supports both string and list-based responses.
    """

    content = response.content

    if isinstance(content, str):
        return content.strip()

    if isinstance(content, list):
        text_parts = []

        for item in content:
            if isinstance(item, str):
                text_parts.append(item)

            elif isinstance(item, dict):
                if item.get("type") == "text":
                    text_parts.append(item.get("text", ""))

            elif hasattr(item, "text"):
                text_parts.append(item.text)

        return "\n".join(
            part for part in text_parts if part
        ).strip()

    return str(content).strip()


def generate_summary(context, summary_length):
    chain = SUMMARY_PROMPT | llm

    response = chain.invoke({
        "context": context,
        "summary_length": summary_length
    })

    return extract_response_text(response)


def answer_question(context, question):
    chain = QA_PROMPT | llm

    response = chain.invoke({
        "context": context,
        "question": question
    })

    return extract_response_text(response)
