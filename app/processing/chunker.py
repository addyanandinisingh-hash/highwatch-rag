
import re
import hashlib


def clean_text(text):
    """
    Clean extracted document text.
    """

    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove excessive spaces and tabs
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def create_chunks(text, chunk_size=800, overlap=120):
    """
    Divide text into overlapping chunks.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be smaller than chunk_size")

    text = clean_text(text)

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + chunk_size, len(text))

        # Try to end at a word boundary
        if end < len(text):
            boundary = text.rfind(" ", start, end)

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = max(end - overlap, start + 1)

    return chunks


def create_chunk_records(document, relative_path=None):
    """
    Create chunks with document metadata.
    """

    if document["status"] != "success":
        return []

    chunks = create_chunks(document["text"])

    records = []

    for index, chunk in enumerate(chunks):

        # Restricted folder documents need restricted access.
        is_restricted = (
            relative_path is not None
            and relative_path.replace("\\", "/").startswith("Restricted/")
        )

        chunk_id = hashlib.sha256(
            f'{document["doc_id"]}_{index}_{chunk}'.encode("utf-8")
        ).hexdigest()[:16]

        records.append({
            "chunk_id": chunk_id,
            "doc_id": document["doc_id"],
            "file_name": document["file_name"],
            "source": document["source"],
            "chunk_index": index,
            "text": chunk,
            "relative_path": relative_path,
            "access_level": "restricted" if is_restricted else "standard"
        })

    return records
