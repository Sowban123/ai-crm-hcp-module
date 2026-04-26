from langchain_groq import ChatGroq # type: ignore
from app.core.config import settings


def get_llm() -> ChatGroq:
    if not settings.groq_api_key:
        raise RuntimeError("GROQ_API_KEY is not configured.")

    return ChatGroq(
        api_key=settings.groq_api_key,

        # ✅ WORKING MODEL (IMPORTANT)
        model="llama-3.1-8b-instant",

        temperature=0.2,
        max_tokens=200,
    )