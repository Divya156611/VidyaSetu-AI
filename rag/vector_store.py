"""
ChromaDB Vector Store & Semantic Retriever for VidyaSetu AI (Phase 6).

Supports:
1. Google Gemini embeddings (`models/text-embedding-004`) when GEMINI_API_KEY
   is configured and reachable.
2. Offline-safe deterministic local vector hashing fallback when GEMINI_API_KEY
   is not yet configured (ensures tests and local previews always work cleanly).
"""

from __future__ import annotations

import hashlib
import math
import re
from pathlib import Path
from typing import Any, Optional

import chromadb
from chromadb.api.types import Documents, EmbeddingFunction, Embeddings
from chromadb.config import Settings as ChromaSettings
from pydantic import BaseModel, Field

from config.settings import (
    CHROMA_PERSIST_DIR,
    get_gemini_api_key,
    get_gemini_embedding_model,
)
from rag.pdf_loader import DocumentChunk, build_chunks_from_scholarships, chunk_pdf_document


class RetrievedChunk(BaseModel):
    """A retrieved knowledge base chunk with citation metadata."""

    chunk_id: str
    text: str
    score: float
    scholarship_id: str
    title: str
    source_url: str
    official_url: str
    last_verified_date: str
    page: int = 1


class LocalHashingEmbeddingFunction(EmbeddingFunction[Documents]):
    """
    Zero-network, deterministic 384-dim feature-hashing embedding function.
    Used automatically when GEMINI_API_KEY is missing or offline so ChromaDB
    retrieval still functions without downloading external model weights.
    """

    def __init__(self, dim: int = 384) -> None:
        self.dim = dim

    @staticmethod
    def name() -> str:
        return "vidyasetu_local_hashing"

    def get_config(self) -> dict[str, Any]:
        return {"dim": self.dim}

    @classmethod
    def build_from_config(cls, config: dict[str, Any]) -> "LocalHashingEmbeddingFunction":
        return cls(dim=int(config.get("dim", 384)))

    def _embed_single(self, text: str) -> list[float]:
        vec = [0.0] * self.dim
        tokens = re.findall(r"[a-z0-9]+", text.lower())
        if not tokens:
            vec[0] = 1.0
            return vec

        # Unigrams + bigrams for better semantic phrase matching
        features = list(tokens) + [f"{tokens[i]}_{tokens[i+1]}" for i in range(len(tokens) - 1)]
        for feat in features:
            digest = hashlib.sha256(feat.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:4], "big") % self.dim
            sign = 1.0 if (digest[4] % 2 == 0) else -1.0
            vec[idx] += sign

        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [v / norm for v in vec]

    def __call__(self, input: Documents) -> Embeddings:
        return [self._embed_single(doc) for doc in input]


class GeminiChromaEmbeddingFunction(EmbeddingFunction[Documents]):
    """ChromaDB wrapper around LangChain's GoogleGenerativeAIEmbeddings."""

    def __init__(self, api_key: str, model: str) -> None:
        from langchain_google_genai import GoogleGenerativeAIEmbeddings

        self._embedder = GoogleGenerativeAIEmbeddings(
            model=model,
            google_api_key=api_key,
            request_options={"timeout": 8},
        )

    @staticmethod
    def name() -> str:
        return "vidyasetu_gemini_embeddings"

    def get_config(self) -> dict[str, Any]:
        return {"model": get_gemini_embedding_model()}

    @classmethod
    def build_from_config(cls, config: dict[str, Any]) -> "GeminiChromaEmbeddingFunction":
        return cls(
            api_key=get_gemini_api_key(),
            model=str(config.get("model") or get_gemini_embedding_model()),
        )

    def __call__(self, input: Documents) -> Embeddings:
        return self._embedder.embed_documents(list(input))


def has_configured_gemini_key(api_key: str | None = None) -> bool:
    """Return True if a non-placeholder GEMINI_API_KEY is available."""
    key = (api_key if api_key is not None else get_gemini_api_key()).strip()
    return bool(key) and "your_google_gemini_api_key" not in key.lower()


class ScholarshipVectorStore:
    """Manages ChromaDB persistence, document ingestion, and semantic search."""

    def __init__(
        self,
        persist_dir: Path | str | None = None,
        use_gemini_embeddings: bool | None = None,
    ) -> None:
        self.persist_dir = Path(persist_dir or CHROMA_PERSIST_DIR)
        self.persist_dir.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(
            path=str(self.persist_dir),
            settings=ChromaSettings(anonymized_telemetry=False),
        )

        if use_gemini_embeddings is None:
            use_gemini_embeddings = has_configured_gemini_key()

        self.embedding_mode = "local"
        self.last_embedding_error: Optional[str] = None
        self._embed_fn: EmbeddingFunction[Documents] = LocalHashingEmbeddingFunction()

        if use_gemini_embeddings:
            try:
                self._embed_fn = GeminiChromaEmbeddingFunction(
                    api_key=get_gemini_api_key(),
                    model=get_gemini_embedding_model(),
                )
                self.embedding_mode = "gemini"
            except Exception as exc:
                # Fall back cleanly to local hashing embeddings
                self.last_embedding_error = f"{type(exc).__name__}: {exc}"
                self._embed_fn = LocalHashingEmbeddingFunction()
                self.embedding_mode = "local"

        collection_name = (
            "vidyasetu_scholarships_gemini"
            if self.embedding_mode == "gemini"
            else "vidyasetu_scholarships_local"
        )
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self._embed_fn,
            metadata={"hnsw:space": "cosine"},
        )

    def count(self) -> int:
        """Return total number of stored chunks."""
        return self.collection.count()

    def upsert_chunks(self, chunks: list[DocumentChunk]) -> int:
        """Insert or update DocumentChunks into ChromaDB."""
        if not chunks:
            return 0
        try:
            self.collection.upsert(
                ids=[c.chunk_id for c in chunks],
                documents=[c.text for c in chunks],
                metadatas=[c.metadata for c in chunks],
            )
            return len(chunks)
        except Exception as exc:
            # If Gemini embedding API call fails (e.g. quota/network/model name), switch cleanly to local mode
            if self.embedding_mode == "gemini":
                self.last_embedding_error = f"{type(exc).__name__}: {exc}"
                self._switch_to_local_fallback()
                self.collection.upsert(
                    ids=[c.chunk_id for c in chunks],
                    documents=[c.text for c in chunks],
                    metadatas=[c.metadata for c in chunks],
                )
                return len(chunks)
            raise

    def _switch_to_local_fallback(self) -> None:
        self.embedding_mode = "local"
        self._embed_fn = LocalHashingEmbeddingFunction()
        self.collection = self.client.get_or_create_collection(
            name="vidyasetu_scholarships_local",
            embedding_function=self._embed_fn,
            metadata={"hnsw:space": "cosine"},
        )

    def ensure_seeded(self, scholarships: list[dict[str, Any]]) -> int:
        """Seed ChromaDB with the verified scholarship catalog if empty."""
        if self.count() > 0:
            return self.count()
        chunks = build_chunks_from_scholarships(scholarships)
        return self.upsert_chunks(chunks)

    def ingest_pdf(
        self,
        pdf_path: str | Path,
        *,
        scholarship_id: str = "USER-UPLOAD",
        title: str | None = None,
        source_url: str = "Uploaded Official PDF",
        last_verified_date: str = "User Uploaded",
    ) -> int:
        """Extract, chunk, and store an official scholarship PDF via PyMuPDF + ChromaDB."""
        chunks = chunk_pdf_document(
            pdf_path,
            scholarship_id=scholarship_id,
            title=title,
            source_url=source_url,
            last_verified_date=last_verified_date,
        )
        return self.upsert_chunks(chunks)

    def retrieve(
        self,
        query: str,
        k: int = 4,
        scholarship_id: Optional[str] = None,
    ) -> list[RetrievedChunk]:
        """Retrieve top-k semantically relevant chunks with citation metadata."""
        if self.count() == 0 or not query.strip():
            return []

        where_filter = {"scholarship_id": scholarship_id} if scholarship_id else None
        try:
            raw = self.collection.query(
                query_texts=[query],
                n_results=min(k, self.count()),
                where=where_filter,
            )
        except Exception as exc:
            if self.embedding_mode == "gemini":
                self.last_embedding_error = f"{type(exc).__name__}: {exc}"
                self._switch_to_local_fallback()
                if self.count() == 0:
                    return []
                raw = self.collection.query(
                    query_texts=[query],
                    n_results=min(k, self.count()),
                    where=where_filter,
                )
            else:
                return []

        ids = (raw.get("ids") or [[]])[0]
        docs = (raw.get("documents") or [[]])[0]
        metas = (raw.get("metadatas") or [[]])[0]
        distances = (raw.get("distances") or [[]])[0]

        results: list[RetrievedChunk] = []
        for cid, doc_text, meta, dist in zip(ids, docs, metas, distances):
            meta = meta or {}
            similarity = max(0.0, round(1.0 - float(dist), 4))
            results.append(
                RetrievedChunk(
                    chunk_id=cid,
                    text=doc_text,
                    score=similarity,
                    scholarship_id=str(meta.get("scholarship_id", "")),
                    title=str(meta.get("title", "Scholarship Guideline")),
                    source_url=str(meta.get("source_url", "https://scholarships.gov.in/")),
                    official_url=str(meta.get("official_url", "https://scholarships.gov.in/")),
                    last_verified_date=str(meta.get("last_verified_date", "Verification required")),
                    page=int(meta.get("page", 1)),
                )
            )
        return results
