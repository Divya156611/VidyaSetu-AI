"""
PDF & Verified Scholarship Knowledge Base Loader (Phase 6).

Uses PyMuPDF (`fitz`) for PDF text extraction and LangChain's
RecursiveCharacterTextSplitter for clean, citation-preserving chunks.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pymupdf
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pydantic import BaseModel, Field


class DocumentChunk(BaseModel):
    """A single text chunk with mandatory source metadata for RAG citations."""

    chunk_id: str
    text: str
    metadata: dict[str, Any] = Field(default_factory=dict)


def extract_pdf_pages(pdf_path: str | Path) -> list[dict[str, Any]]:
    """Extract text page-by-page from a PDF using PyMuPDF."""
    path = Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF file not found: {path}")

    pages: list[dict[str, Any]] = []
    with pymupdf.open(path) as doc:
        for page_index, page in enumerate(doc, start=1):
            text = page.get_text("text").strip()
            if text:
                pages.append({"page": page_index, "text": text})
    return pages


def chunk_pdf_document(
    pdf_path: str | Path,
    *,
    scholarship_id: str = "USER-UPLOAD",
    title: str | None = None,
    source_url: str = "Uploaded Official PDF",
    last_verified_date: str = "User Uploaded",
    chunk_size: int = 750,
    chunk_overlap: int = 120,
) -> list[DocumentChunk]:
    """Extract and split a PDF document into ChromaDB-ready DocumentChunks."""
    path = Path(pdf_path)
    doc_title = title or path.stem
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks: list[DocumentChunk] = []
    pages = extract_pdf_pages(path)
    for page_data in pages:
        split_texts = splitter.split_text(page_data["text"])
        for idx, segment in enumerate(split_texts):
            chunk_id = f"{scholarship_id}_p{page_data['page']}_c{idx}_{path.stem}"
            chunks.append(
                DocumentChunk(
                    chunk_id=chunk_id,
                    text=segment,
                    metadata={
                        "scholarship_id": scholarship_id,
                        "title": doc_title,
                        "source_url": source_url,
                        "official_url": source_url,
                        "last_verified_date": last_verified_date,
                        "page": page_data["page"],
                        "doc_type": "pdf",
                    },
                )
            )
    return chunks


def build_chunks_from_scholarships(
    scholarships: list[dict[str, Any]],
    chunk_size: int = 750,
    chunk_overlap: int = 100,
) -> list[DocumentChunk]:
    """
    Convert the verified scholarship catalog into structured RAG chunks
    so every scheme's official guidelines, documents, process, and source
    citations are searchable via ChromaDB.
    """
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )

    chunks: list[DocumentChunk] = []
    for sch in scholarships:
        docs_list = ", ".join(sch.get("required_documents", []))
        levels = ", ".join(sch.get("education_levels", []))
        courses = ", ".join(sch.get("courses", []))
        notes = sch.get("criteria", {}).get("notes") or ""

        full_text = (
            f"Scholarship ID: {sch['id']}\n"
            f"Scholarship Name: {sch['name']}\n"
            f"Provider: {sch['provider']}\n"
            f"Type: {sch['scholarship_type']} | Scope: {sch['state_scope']}\n"
            f"Education Levels: {levels}\n"
            f"Courses: {courses}\n"
            f"Description: {sch['description']}\n"
            f"Eligibility Conditions: {sch['eligibility_summary']}\n"
            f"Benefits: {sch['benefits']}\n"
            f"Required Documents: {docs_list}\n"
            f"Application Process:\n{sch['application_process']}\n"
            f"Application Deadline: {sch['application_deadline']}\n"
            f"Official Portal: {sch['official_url']}\n"
            f"Source Reference: {sch['source_url']} (Last verified: {sch['last_verified_date']})\n"
            f"Additional Notes: {notes}"
        ).strip()

        segments = splitter.split_text(full_text)
        for idx, segment in enumerate(segments):
            chunks.append(
                DocumentChunk(
                    chunk_id=f"{sch['id']}_kb_{idx}",
                    text=segment,
                    metadata={
                        "scholarship_id": sch["id"],
                        "title": sch["name"],
                        "provider": sch["provider"],
                        "source_url": sch["source_url"],
                        "official_url": sch["official_url"],
                        "last_verified_date": sch["last_verified_date"],
                        "page": 1,
                        "doc_type": "verified_catalog",
                    },
                )
            )
    return chunks
