
from pathlib import Path

from app.processing.document_loader import load_document
from app.processing.chunker import create_chunk_records
from app.embedding.embedder import Embedder
from app.search.vector_store import VectorStore
from app.search.retriever import Retriever


DATA_DIR = Path("data/nimbus_sample_data/drive_upload")

all_records = []

# 1. Load and chunk documents
for file_path in DATA_DIR.rglob("*"):

    if not file_path.is_file():
        continue

    document = load_document(file_path)

    if document["status"] != "success":
        continue

    relative_path = file_path.relative_to(DATA_DIR).as_posix()

    records = create_chunk_records(
        document,
        relative_path=relative_path
    )

    all_records.extend(records)


# 2. Generate embeddings
embedder = Embedder()

texts = [record["text"] for record in all_records]

embeddings = embedder.generate_embeddings(texts)


# 3. Build FAISS index
vector_store = VectorStore(dimension=384)

vector_store.add_documents(
    embeddings,
    all_records
)


# 4. Create retriever
retriever = Retriever(
    embedder=embedder,
    vector_store=vector_store
)


# 5. Ask a question
question = "What is the refund policy?"

results = retriever.retrieve(
    question,
    top_k=5
)


# 6. Display retrieved results
print("\nQUESTION:", question)

print("\nRETRIEVED DOCUMENTS")
print("=" * 60)

for result in results:

    print("\nSource:", result["file_name"])
    print("Chunk:", result["chunk_index"])
    print("Access:", result["access_level"])
    print("Similarity:", round(result["similarity_score"], 4))
    print("Content:")
    print(result["text"][:400])

    print("-" * 60)

print("\nTotal retrieved chunks:", len(results))

