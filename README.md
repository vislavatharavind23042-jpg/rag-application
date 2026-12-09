
# RAG Application

A Retrieval-Augmented Generation (RAG) application that allows users to upload documents and ask questions. The system retrieves relevant document chunks, reranks them, and generates answers with source citations using an LLM.

## Features

- Upload PDF and TXT documents.
- Paste document text manually.
- Extract and split documents into chunks.
- Generate embeddings using Cohere.
- Store document vectors in Qdrant Cloud.
- Retrieve relevant chunks using semantic search.
- Rerank retrieved chunks using Cohere Rerank.
- Generate answers using Groq LLM.
- Display source citations for generated answers.
- Show retrieval time, generation time, token usage, and estimated cost.
- Handle questions outside the uploaded knowledge base.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, TypeScript, Vite |
| Backend | Python, FastAPI |
| Embedding Model | Cohere embed-v4.0 |
| Vector Database | Qdrant Cloud |
| Reranker | Cohere rerank-v3.5 |
| LLM | Groq openai/gpt-oss-20b |
| PDF Processing | PyPDF |
| Text Chunking | LangChain Text Splitters |

## Project Structure

```text
rag-application/
│
├── app/
│   ├── chunking.py
│   ├── embeddings.py
│   ├── llm.py
│   ├── pdf_reader.py
│   ├── reranking.py
│   ├── retrieval.py
│   ├── routes.py
│   └── vector_db.py
│
├── frontend/
│
├── evaluation/
│   └── gold_qa.json
│
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Architecture

Document Upload → Text Extraction → Chunking → Embedding Generation → Qdrant Cloud

User Question → Query Embedding → Vector Search → Cohere Reranking → Relevant Context → Groq LLM → Answer with Citations

## Chunking Configuration

- Chunking strategy: Recursive Character Text Splitting
- Chunk size: 1000 characters
- Chunk overlap: 150 characters
- Section-aware chunking: Enabled
- Metadata: Document title, document ID, chunk index, source, position, and section.

## Retrieval Configuration

- Vector database: Qdrant Cloud
- Similarity metric: Cosine Similarity
- Embedding dimensions: 1024
- Initial retrieval: Top 10 chunks
- Reranker: Cohere rerank-v3.5
- Final context: Top 4 reranked chunks

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/vislavatharavind23042-jpg/rag-application.git
cd rag-application
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install backend dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

Add your own API keys and Qdrant credentials.

### 5. Start the backend

```bash
uvicorn main:app --reload
```

Backend URL:

http://127.0.0.1:8000

### 6. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL:

http://localhost:5173

## Evaluation

Five manually prepared question-answer examples are available in:

`evaluation/gold_qa.json`

Evaluation criteria:

- Answer correctness
- Retrieval relevance
- Citation accuracy
- Out-of-context question handling

Preliminary manual testing:

| Test | Result |
|---|---|
| Solar energy question | Pass |
| Wind energy question | Pass |
| Electric vehicle question | Pass |
| Out-of-context question | Pass |

These are preliminary manual observations, not a complete quantitative benchmark.

## Deployment

Frontend: https://rag-application-iota.vercel.app

Backend: https://rag-application-api-7xe6.onrender.com

## Future Improvements

- Quantitative retrieval evaluation using Precision@K and Recall@K.
- Support for scanned PDFs using OCR.
- Retrieval latency optimization.
- Improved document filtering and management.

## Author

Developed as a Mini RAG application project.
