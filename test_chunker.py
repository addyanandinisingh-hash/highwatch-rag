
from pathlib import Path

from app.processing.document_loader import load_document
from app.processing.chunker import create_chunk_records


DATA_DIR = Path("data/nimbus_sample_data/drive_upload")

total_documents = 0
total_chunks = 0

for file_path in DATA_DIR.rglob("*"):

    if not file_path.is_file():
        continue

    document = load_document(file_path)

    relative_path = file_path.relative_to(DATA_DIR).as_posix()

    chunks = create_chunk_records(
        document,
        relative_path=relative_path
    )

    if document["status"] == "success":
        total_documents += 1
        total_chunks += len(chunks)

        print("-" * 60)
        print("File:", document["file_name"])
        print("Chunks:", len(chunks))
        print("Access:", chunks[0]["access_level"])

        print("\nFirst chunk preview:")
        print(chunks[0]["text"][:200])

print("\n" + "=" * 60)
print("TOTAL SUCCESSFUL DOCUMENTS:", total_documents)
print("TOTAL CHUNKS:", total_chunks)
