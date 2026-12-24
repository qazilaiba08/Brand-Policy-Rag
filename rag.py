import json
import faiss
import numpy as np
from pathlib import Path
from sentence_transformers import SentenceTransformer
from groq import Groq

# Configuration Fallbacks
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
GROQ_MODEL = "openai/gpt-oss-120b"
TOP_K = 4
SIMILARITY_THRESHOLD = 0.30
INDEX_PATH = Path("index.faiss")
CHUNKS_PATH = Path("chunks.json")
MAX_ANSWER_TOKENS = 700
TEMPERATURE = 0

def load_embedding_model():
    return SentenceTransformer(EMBEDDING_MODEL)

def load_vector_database():
    if not INDEX_PATH.exists():
        raise FileNotFoundError("index.faiss is missing.")
    if not CHUNKS_PATH.exists():
        raise FileNotFoundError("chunks.json is missing.")
    index = faiss.read_index(str(INDEX_PATH))
    with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
        chunks = json.load(file)
    return index, chunks

def retrieve_documents(question, index, chunks):
    model = load_embedding_model()
    query_embedding = model.encode([question], convert_to_numpy=True, normalize_embeddings=True)
    query_embedding = np.asarray(query_embedding, dtype="float32")
    scores, indices = index.search(query_embedding, min(TOP_K, index.ntotal))
    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1 or float(score) < SIMILARITY_THRESHOLD:
            continue
        results.append({
            "text": chunks[idx]["text"],
            "file_name": chunks[idx]["file_name"],
            "page_number": chunks[idx]["page_number"],
            "score": float(score)
        })
    return results

def generate_answer(question, retrieved_chunks, api_key):
    if not retrieved_chunks:
        return ("I could not find this in our policy documents.", [])
    client = Groq(api_key=api_key)
    context = "\n\n".join([
        f"DOCUMENT {i}\nFILE: {item['file_name']}\nPAGE: {item['page_number']}\nCONTENT:\n{item['text']}"
        for i, item in enumerate(retrieved_chunks, start=1)
    ])
    system_prompt = """You are the official policy assistant for ZARPOSH JEWELLERS.
STRICT RULES:
1. Answer ONLY using the supplied document context.
2. Never use your general knowledge, training data, or assumptions.
3. If the answer is not explicitly supported by the supplied documents, respond exactly:
   I could not find this in our policy documents.
4. Never invent dates, prices, conditions, or policies.
Your entire answer must be grounded in the supplied context."""
    user_prompt = f"QUESTION:\n{question}\n\nRETRIEVED DOCUMENT CONTEXT:\n<context>\n{context}\n</context>\n\nAnswer the question using only the context."
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}],
        temperature=TEMPERATURE,
        max_completion_tokens=MAX_ANSWER_TOKENS
    )
    return response.choices[0].message.content.strip(), retrieved_chunks

def ask_question(question, api_key, index, chunks):
    retrieved = retrieve_documents(question, index, chunks)
    return generate_answer(question, retrieved, api_key)