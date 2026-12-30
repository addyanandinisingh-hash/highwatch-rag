
from pathlib import Path

import pymupdf
from docx import Document


def read_pdf(file_path):
    """Extract text from a PDF file."""

    try:
        text_parts = []

        with pymupdf.open(file_path) as pdf:
            if pdf.is_encrypted:
                return {
                    "text": "",
                    "status": "locked",
                    "error": "PDF is password protected"
                }

            for page in pdf:
                text_parts.append(page.get_text())

        text = "\n".join(text_parts).strip()

        if not text:
            return {
                "text": "",
                "status": "needs_ocr",
                "error": "No extractable text found in PDF"
            }

        return {
            "text": text,
            "status": "success",
            "error": None
        }

    except Exception as e:
        return {
            "text": "",
            "status": "failed",
            "error": str(e)
        }


def read_docx(file_path):
    """Extract text from a Word document."""

    try:
        document = Document(file_path)

        paragraphs = [
            paragraph.text
            for paragraph in document.paragraphs
            if paragraph.text.strip()
        ]

        # Also extract text from tables.
        for table in document.tables:
            for row in table.rows:
                paragraphs.append(
                    " | ".join(cell.text for cell in row.cells)
                )

        text = "\n".join(paragraphs).strip()

        if not text:
            return {
                "text": "",
                "status": "empty",
                "error": "Word document contains no text"
            }

        return {
            "text": text,
            "status": "success",
            "error": None
        }

    except Exception as e:
        return {
            "text": "",
            "status": "failed",
            "error": str(e)
        }


def read_txt(file_path):
    """Read text files with different encodings."""

    encodings = ["utf-8", "utf-8-sig", "cp1252", "latin-1"]

    for encoding in encodings:
        try:
            text = Path(file_path).read_text(
                encoding=encoding
            ).strip()

            if not text:
                return {
                    "text": "",
                    "status": "empty",
                    "error": "Text file is empty"
                }

            return {
                "text": text,
                "status": "success",
                "error": None
            }

        except UnicodeDecodeError:
            continue

        except Exception as e:
            return {
                "text": "",
                "status": "failed",
                "error": str(e)
            }

    return {
        "text": "",
        "status": "failed",
        "error": "Unable to decode text file"
    }


def load_document(file_path):
    """
    Load a document and return its text and metadata.

    Supported formats:
    PDF, DOCX, TXT
    """

    file_path = Path(file_path)

    result = {
        "doc_id": file_path.stem,
        "file_name": file_path.name,
        "file_path": str(file_path),
        "source": "gdrive",
        "text": "",
        "status": "unsupported",
        "error": None
    }

    if not file_path.exists():
        result["status"] = "failed"
        result["error"] = "File does not exist"
        return result

    extension = file_path.suffix.lower()

    if extension == ".pdf":
        content = read_pdf(file_path)

    elif extension == ".docx":
        content = read_docx(file_path)

    elif extension == ".txt":
        content = read_txt(file_path)

    else:
        result["error"] = "Unsupported file format"
        return result

    result.update(content)

    return result
