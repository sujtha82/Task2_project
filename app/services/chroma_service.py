import chromadb
from typing import List, Dict, Any
import os
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)


def get_chroma_client():
    os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)
    return chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)


def get_collection():
    client = get_chroma_client()
    return client.get_or_create_collection(
        name=settings.CHROMA_COLLECTION,
        metadata={"hnsw:space": "cosine"},
    )


def chunk_text(text: str, chunk_size: int = 400, overlap: int = 50) -> List[str]:
    words = text.split()
    chunks, start = [], 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunks.append(" ".join(words[start:end]))
        start += chunk_size - overlap
    return chunks


def ingest_documents(docs_dir: str) -> int:
    collection = get_collection()
    ingested = 0
    for filename in os.listdir(docs_dir):
        if not (filename.endswith(".txt") or filename.endswith(".md")):
            continue
        filepath = os.path.join(docs_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        chunks = chunk_text(content)
        for i, chunk in enumerate(chunks):
            doc_id = f"{filename}_chunk_{i}"
            collection.upsert(
                ids=[doc_id],
                documents=[chunk],
                metadatas=[{
                    "doc_id": doc_id,
                    "source": filename,
                    "doc_link": f"file://data/docs/{filename}",
                    "chunk_index": i,
                }],
            )
            ingested += 1
    logger.info(f"Ingested {ingested} chunks from {docs_dir}")
    return ingested


def retrieve(query: str, top_k: int = None) -> List[Dict[str, Any]]:
    if top_k is None:
        top_k = settings.TOP_K
    collection = get_collection()
    results = collection.query(
        query_texts=[query],
        n_results=top_k,
        include=["documents", "metadatas", "distances"],
    )
    evidence = []
    if results["documents"] and results["documents"][0]:
        for doc, meta, dist in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0],
        ):
            evidence.append({
                "quote": doc[:300],
                "source": meta.get("source", ""),
                "doc_link": meta.get("doc_link", ""),
                "doc_id": meta.get("doc_id", ""),
                "score": 1 - dist,
            })
    return evidence
