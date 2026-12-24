
# ZARPOSH AI Policy Assistant

A PDF-based Retrieval-Augmented Generation (RAG)
chatbot built with Streamlit, Groq, Sentence Transformers,
and FAISS.

## Features

- Search six brand policy PDFs.
- Extract PDF text page by page.
- Generate normalized embeddings.
- Store vectors using FAISS.
- Retrieve relevant policy chunks.
- Generate answers using Groq.
- Display source filenames and page numbers.
- Refuse unsupported questions.

## Technology Stack

- Python 3.12
- Streamlit
- Groq API
- FAISS
- Sentence Transformers
- PyMuPDF

## Project Structure

brand_rag/
    app.py
    rag.py
    config.py
    requirements.txt
    README.md
    .gitignore
    index.faiss
    chunks.json

## Installation

Install Python 3.12.

Install dependencies:

    pip install -r requirements.txt

## Configure API Key

Create a file:

    .streamlit/secrets.toml

Add:

    GROQ_API_KEY = "your_actual_groq_api_key"

Never upload secrets.toml to GitHub.

## Run Locally

    streamlit run app.py

## Deployment

1. Upload project files to GitHub.
2. Open Streamlit Community Cloud.
3. Connect your GitHub repository.
4. Select app.py.
5. Select Python 3.12.
6. Add GROQ_API_KEY in the Secrets section.
7. Deploy.

## RAG Workflow

PDF -> Text Extraction -> Chunking -> Embeddings
-> FAISS -> Retrieval -> Groq -> Answer with Sources

## Important

This project includes demonstration policy PDFs.
Replace them with approved brand policies before
using the application in production.
