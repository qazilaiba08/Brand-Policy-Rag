from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent

# Embedding model
EMBEDDING_MODEL = (
    "sentence-transformers/all-MiniLM-L6-v2"
)

# Groq LLM
GROQ_MODEL = "openai/gpt-oss-120b"

# Retrieval settings
TOP_K = 4

# Similarity threshold
SIMILARITY_THRESHOLD = 0.30

# Chunk settings
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150

# Saved files
INDEX_PATH = BASE_DIR / "index.faiss"

CHUNKS_PATH = BASE_DIR / "chunks.json"

[theme]
base = "light"
primaryColor = "#7C5CBF"
backgroundColor = "#F8F8FC"
secondaryBackgroundColor = "#FFFFFF"
textColor = "#25243A"

# Answer settings
MAX_ANSWER_TOKENS = 700
TEMPERATURE = 0
