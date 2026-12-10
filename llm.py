"""The ONLY file that knows which provider we use. Swap here to change cloud LLM."""
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
import config


def get_llm():
    # Temperature left unset on purpose: newer Gemini models pick their own default.
    return ChatGoogleGenerativeAI(model=config.CHAT_MODEL)


def get_embeddings():
    return GoogleGenerativeAIEmbeddings(model=config.EMBED_MODEL)
