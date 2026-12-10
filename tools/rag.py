import functools
import json

import faiss
import numpy as np
from langsmith import traceable
from sentence_transformers import SentenceTransformer

import config


@functools.lru_cache(maxsize=1)
def _model():
    return SentenceTransformer(config.EMBEDDING_MODEL)


@functools.lru_cache(maxsize=1)
def _index():
    data = json.loads(config.DATA_PATH.read_text(encoding="utf-8"))
    records = [{
        "record_id": r["record_id"], "pmid": None, "source_type": "synthetic",
        "title": r["title"], "year": r["publication_year"],
        "publication_types": r["publication_types"], "abstract": r["abstract"], "url": None,
    } for r in data["records"]]
    vecs = _model().encode([f"{r['title']}. {r['abstract']}" for r in records], normalize_embeddings=True)
    index = faiss.IndexFlatIP(vecs.shape[1])  # inner product on normalised vectors = cosine similarity
    index.add(np.asarray(vecs, dtype="float32"))
    return index, records


@traceable(name="rag_search", run_type="retriever")
def search_rag(question: str, top_k: int | None = None) -> list[dict]:
    index, records = _index()
    q = _model().encode([question], normalize_embeddings=True)
    scores, ids = index.search(np.asarray(q, dtype="float32"), min(top_k or config.RAG_TOP_K, len(records)))
    return [{**records[i], "score": float(s)} for s, i in zip(scores[0], ids[0])
            if i >= 0 and s >= config.RAG_MIN_SCORE]