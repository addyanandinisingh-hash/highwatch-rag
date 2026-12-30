
from pathlib import Path

from app.processing.document_loader import load_document

DATA_DIR = Path("data/nimbus_sample_data/drive_upload")

for file_path in DATA_DIR.rglob("*"):

    if not file_path.is_file():
        continue

    result = load_document(file_path)

    print("-" * 60)
    print("File:", result["file_name"])
    print("Status:", result["status"])

    if result["status"] == "success":
        print("Characters extracted:", len(result["text"]))

    elif result["error"]:
        print("Issue:", result["error"])
