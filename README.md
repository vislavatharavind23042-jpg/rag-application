# RAG Application

A Retrieval-Augmented Generation (RAG) application that allows users to upload documents and ask questions. It retrieves relevant document chunks, reranks them, and generates context-grounded answers with source citations using an LLM.

## Live Demo

- **Frontend:** https://rag-application-iota.vercel.app
- **Backend:** https://rag-application-api-7xe6.onrender.com
- **GitHub:** https://github.com/vislavatharavind23042-jpg/rag-application

## Features

- Upload PDF and TXT documents.
- Paste document text manually.
- Extract text from PDFs.
- Split documents into section-aware chunks.
- Generate embeddings using Cohere.
- Store embeddings in Qdrant Cloud.
- Retrieve relevant chunks using semantic search.
- Rerank retrieved chunks using Cohere Rerank.
- Generate answers using Groq LLM.
- Display inline citations and supporting source excerpts.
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

## Architecture

### Document Ingestion

1. User uploads a PDF/TXT file or enters document text.
2. Text is extracted from the document.
3. The text is divided into section-aware chunks.
4. Cohere generates embeddings for each chunk.
5. Embeddings and metadata are stored in Qdrant Cloud.

### Question Answering

1. User submits a question.
2. Cohere generates the query embedding.
3. Qdrant performs vector similarity search and retrieves the top 10 chunks.
4. Cohere Rerank reranks the retrieved chunks.
5. The top 4 relevant chunks are selected as context.
6. Groq generates an answer using the selected context.
7. The application displays the answer with source citations and performance metrics.

## Chunking Configuration

- **Strategy:** Recursive Character Text Splitting
- **Chunk size:** 1000 characters
- **Chunk overlap:** 150 characters
- **Section-aware chunking:** Enabled
- **Metadata:** Document title, document ID, chunk index, source, text position, and section.

## Retrieval and Index Configuration

- **Vector database:** Qdrant Cloud
- **Collection name:** `rag_documents`
- **Similarity metric:** Cosine Similarity
- **Embedding model:** Cohere embed-v4.0
- **Embedding dimensions:** 1024
- **Initial retrieval:** Top 10 chunks
- **Reranker:** Cohere rerank-v3.5
- **Final context:** Top 4 reranked chunks

### Stored Metadata

Each vector record stores:

- `document_id`
- `title`
- `text`
- `chunk_index`
- `source`
- `position`
- `section`

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check backend health |
| POST | `/ingest` | Ingest manually entered text |
| POST | `/ingest-pdf` | Upload and process a PDF |
| POST | `/retrieve` | Retrieve and rerank relevant chunks |
| POST | `/ask` | Generate an answer with citations |

Interactive API documentation:

https://rag-application-api-7xe6.onrender.com/docs

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/vislavatharavind23042-jpg/rag-application.git
cd rag-application
```

### 2. Create a Python virtual environment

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

### 4. Configure backend environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Add your credentials:

```env
COHERE_API_KEY=your_cohere_api_key
QDRANT_URL=your_qdrant_cloud_url
QDRANT_API_KEY=your_qdrant_api_key
GROQ_API_KEY=your_groq_api_key
```

Never commit your actual `.env` file or API keys.

### 5. Start the backend

```bash
uvicorn main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

### 6. Configure and start the frontend

Open another terminal:

```bash
cd frontend
npm install
```

Create a `.env` file inside the frontend directory:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Start the frontend:

```bash
npm run dev
```

Frontend URL:

`http://localhost:5173`

## Evaluation

Five manually prepared question-answer examples are available in:

`evaluation/gold_qa.json`

### Evaluation Criteria

- **Answer correctness:** Whether the generated answer addresses the question accurately.
- **Retrieval relevance:** Whether retrieved chunks contain information relevant to the question.
- **Citation accuracy:** Whether cited sources support the generated answer.
- **Out-of-context handling:** Whether the system identifies questions that cannot be answered from the available documents.

### Preliminary Manual Test Results

| Test Case | Result |
|---|---|
| Solar energy question | Pass |
| Wind energy question | Pass |
| Electric vehicle question | Pass |
| Out-of-context question | Pass |
| Additional solar system components question | Pending |

These results are based on preliminary manual testing. A complete quantitative evaluation using metrics such as Precision@K and Recall@K has not yet been performed.

### Performance Monitoring

The application displays:

- Retrieval time
- Generation time
- Total response time
- Prompt tokens
- Completion tokens
- Total tokens
- Estimated API cost

The displayed API cost is an estimate based on configured pricing assumptions and may differ from actual provider billing.

## Deployment

- **Frontend hosting:** Vercel
- **Backend hosting:** Render
- **Vector database:** Qdrant Cloud

The frontend communicates with the deployed FastAPI backend through the configured API URL.

## Limitations

- Scanned PDFs requiring OCR are not currently supported.
- Retrieval searches across all ingested documents.
- Evaluation currently relies on preliminary manual testing rather than a full automated benchmark.
- API cost values are estimates.
- The free-tier backend hosting may introduce cold-start delays.

## Remarks

### Design Trade-offs

- Recursive character-based chunking with a 1000-character chunk size and 150-character overlap provides a simple way to preserve context.
- Retrieving 10 candidates and reranking them to 4 balances retrieval coverage with the amount of context sent to the LLM.
- Qdrant Cloud provides managed vector storage without requiring self-hosted infrastructure.
- The application uses separate embedding, reranking, and generation services to keep the retrieval pipeline modular.

### Future Improvements

- Add OCR support for scanned PDFs.
- Implement document-specific filtering and deletion.
- Add automated evaluation using Precision@K and Recall@K.
- Expand the evaluation dataset.
- Optimize retrieval latency and API usage.
- Add streaming responses and conversation history.
- Improve production monitoring and reliability.

## Author

**Aravind**

- **Resume:** [View Resume](https://drive.google.com/drive/folders/1LjPFzlNVyeVGJ1yuF-1-Kgxuiblwoj57?usp=sharing)
- **GitHub:** https://github.com/vislavatharavind23042-jpg

Developed as a Mini RAG application project.