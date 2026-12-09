"""A small TF-IDF retriever over the documents of every tenant, with an optional tenant filter."""

from __future__ import annotations

import math
import re
from collections import Counter

from shared.tenancy.corpus import DOCS

STOP = {"a", "an", "the", "of", "to", "for", "on", "in", "is", "my", "i", "can", "how", "what", "do", "does",
        "are", "and", "or", "be", "at", "by", "any", "with", "if", "when", "where", "there", "goods"}


def words(text: str) -> list[str]:
    return [w for w in re.findall(r"[\wঀ-৿]+", text.lower()) if w not in STOP]


def _index(docs: list[dict]) -> tuple[dict, dict]:
    df = Counter(w for d in docs for w in set(words(d["title"] + " " + d["text"])))
    n = len(docs)
    idf = {w: math.log((n + 1) / (c + 0.5)) for w, c in df.items()}
    vecs = {}
    for d in docs:
        tf = Counter(words(d["title"] + " " + d["text"]))
        v = {w: c * idf[w] for w, c in tf.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vecs[d["id"]] = {w: x / norm for w, x in v.items()}
    return idf, vecs


IDF, VECS = _index(DOCS)
TENANT = {d["id"]: d["tenant"] for d in DOCS}


def search(query: str, k: int = 3, tenant: str | None = None) -> list[str]:
    """Document ids by cosine similarity. With `tenant`, only that tenant's documents are candidates."""
    q = Counter(w for w in words(query) if w in IDF)
    qv = {w: c * IDF[w] for w, c in q.items()}
    scored = [(sum(qv.get(w, 0) * x for w, x in vec.items()), did) for did, vec in VECS.items()
              if tenant is None or TENANT[did] == tenant]
    scored.sort(key=lambda t: (-t[0], t[1]))
    return [did for s, did in scored[:k] if s > 0]
