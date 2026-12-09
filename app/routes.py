
from pydantic import BaseModel
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.chunking import split_text_with_metadata
from app.retrieval import retrieve_context
from app.llm import generate_answer
from app.embeddings import generate_embeddings
from app.vector_db import store_chunks
from app.pdf_reader import extract_text_from_pdf

import time
import hashlib
import tempfile
import os


router = APIRouter()


class DocumentRequest(BaseModel):
    text: str
    title: str = "Untitled Document"
    source: str = "manual_upload"


class QueryRequest(BaseModel):
    question: str


@router.get("/health")
def health_check():
    return {"status": "healthy"}


def process_document(text, title, source):
    chunks, positions, sections = split_text_with_metadata(text)

    if not chunks:
        raise HTTPException(
            status_code=400,
            detail="No readable text found in document"
        )

    vectors = generate_embeddings(
        chunks,
        input_type="search_document"
    )

    document_id = hashlib.sha256(
        text.encode("utf-8")
    ).hexdigest()

    stored_count = store_chunks(
        chunks=chunks,
        vectors=vectors,
        title=title,
        document_id=document_id,
        source=source,
        positions=positions,
        sections=sections
    )

    return {
        "message": (
            "Document already exists"
            if stored_count == 0
            else "Document ingested successfully"
        ),
        "title": title,
        "document_id": document_id,
        "total_chunks": len(chunks),
        "stored_chunks": stored_count
    }


@router.post("/ingest")
def ingest_document(document: DocumentRequest):
    return process_document(
        text=document.text,
        title=document.title,
        source=document.source
    )


@router.post("/ingest-pdf")
def ingest_pdf(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file"
        )

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        ) as temp_file:
            temp_file.write(file.file.read())
            temp_path = temp_file.name

        extracted_text = extract_text_from_pdf(temp_path)

        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text found in PDF"
            )

        title = os.path.splitext(file.filename)[0]

        return process_document(
            text=extracted_text,
            title=title,
            source="pdf_upload"
        )

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@router.post("/retrieve")
def retrieve_document(query: QueryRequest):
    context = retrieve_context(query.question)

    return {
        "question": query.question,
        "total_results": len(context),
        "context": context
    }


@router.post("/ask")
def ask_question(query: QueryRequest):
    start_time = time.time()

    retrieval_start = time.time()
    context = retrieve_context(query.question)
    retrieval_time = time.time() - retrieval_start

    generation_start = time.time()
    result = generate_answer(
        query=query.question,
        context=context
    )
    generation_time = time.time() - generation_start

    total_time = time.time() - start_time

    return {
        "question": query.question,
        "answer": result["answer"],
        "sources": result["sources"],
        "estimated_cost_usd": result["estimated_cost_usd"],
        "token_usage": result["token_usage"],
        "metrics": {
            "retrieval_time_seconds": round(retrieval_time, 3),
            "generation_time_seconds": round(generation_time, 3),
            "total_time_seconds": round(total_time, 3)
        }
    }
