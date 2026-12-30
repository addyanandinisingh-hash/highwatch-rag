
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.processing.document_loader import load_document
from app.processing.chunker import create_chunk_records
from app.embedding.embedder import Embedder
from app.search.vector_store import VectorStore
from app.search.retriever import Retriever
from app.answer_generator import AnswerGenerator


app = FastAPI(
    title="Highwatch AI - Google Drive RAG",
    description="Document question-answering system using RAG",
    version="1.0.0"
)

DATA_FOLDER = Path("data/nimbus_sample_data/drive_upload")

embedder = Embedder()
vector_store = VectorStore()
retriever = Retriever(embedder, vector_store)
answer_generator = AnswerGenerator()


class AskRequest(BaseModel):
    query: str


@app.get("/")
def home():
    return {
        "message": "Highwatch RAG API is running",
        "endpoints": ["/sync-drive", "/ask", "/docs"]
    }


@app.post("/sync-drive")
def sync_drive():
    global vector_store, retriever

    if not DATA_FOLDER.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Data folder not found: {DATA_FOLDER}"
        )

    vector_store = VectorStore()
    retriever = Retriever(embedder, vector_store)

    all_records = []
    processed = 0
    skipped = []

    for file_path in DATA_FOLDER.rglob("*"):

        if not file_path.is_file():
            continue

        document = load_document(str(file_path))

        relative_path = str(
            file_path.relative_to(DATA_FOLDER)
        )

        if document["status"] != "success":
            skipped.append({
                "file": file_path.name,
                "status": document["status"]
            })
            continue

        records = create_chunk_records(
            document,
            relative_path=relative_path
        )

        all_records.extend(records)
        processed += 1

    if all_records:
        texts = [record["text"] for record in all_records]
        embeddings = embedder.generate_embeddings(texts)

        vector_store.add_documents(
            embeddings,
            all_records
        )

    return {
        "message": "Local document sync completed",
        "processed_documents": processed,
        "total_chunks": len(all_records),
        "skipped_documents": skipped
    }


@app.post("/ask")
def ask_question(request: AskRequest):

    if not request.query.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    results = retriever.retrieve(
        request.query,
        top_k=5,
        allowed_access_levels=("standard",)
    )

    result = answer_generator.generate_answer(
        request.query,
        results
    )

    return result
