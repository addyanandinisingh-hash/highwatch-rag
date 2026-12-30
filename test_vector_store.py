
from pathlib import Path

from app.processing.document_loader import load_document
from app.processing.chunker import create_chunk_records
from app.embedding.embedder import Embedder
from app.search.vector_store import VectorStore


DATA_DIR = Path("data/nimbus_sample_data/drive_upload")

all_records = []

# Step 1: Load and chunk documents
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


print("Total chunks:", len(all_records))


# Step 2: Generate embeddings
embedder = Embedder()

texts = [record["text"] for record in all_records]

embeddings = embedder.generate_embeddings(texts)


# Step 3: Store vectors in FAISS
vector_store = VectorStore(dimension=384)

vector_store.add_documents(
    embeddings,
    all_records
)

print("Vectors stored:", vector_store.index.ntotal)


# Step 4: Search using a question
question = "How many days do customers have to request a refund?"

query_embedding = embedder.generate_query_embedding(question)

results = vector_store.search(
    query_embedding,
    top_k=3
)


# Step 5: Display results
print("\nQUESTION:", question)
print("\nRELEVANT DOCUMENT CHUNKS")
print("=" * 60)

for result in results:

    print("\nFile:", result["file_name"])
    print("Chunk:", result["chunk_index"])
    print("Access:", result["access_level"])
    print("Similarity:", round(result["similarity_score"], 4))
    print("Text:", result["text"][:400])
    print("-" * 60)
