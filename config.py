import os
from dotenv import load_dotenv

load_dotenv()

CHAT_MODEL = os.getenv("CHAT_MODEL", "gemini-3.5-flash-lite")
EMBED_MODEL = os.getenv("EMBED_MODEL", "gemini-embedding-001")

NOTES_DIR = "data/notes"
CHROMA_DIR = "data/chroma"
TOP_K = 4  # EXPERIMENT: try 2, 4, 8 and compare answers
