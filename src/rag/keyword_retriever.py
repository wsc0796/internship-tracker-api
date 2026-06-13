import jieba

_CHUNK_SIZE = 200


def _chunk_text(text: str, size: int = _CHUNK_SIZE) -> list[str]:
    return [text[i : i + size] for i in range(0, len(text), size)]


def _tokenize(text: str) -> set[str]:
    return set(jieba.cut(text.lower()))


def retrieve(
    query: str,
    documents: list[dict],
    top_k: int = 5,
) -> list[dict]:
    """Keyword-based retrieval using jieba tokenization and TF matching.

    Args:
        query: User question.
        documents: List of dicts with keys ``id``, ``title``, ``content``.
        top_k: Number of results to return.

    Returns:
        List of dicts with keys ``document_id``, ``title``, ``snippet``, ``score``.
    """
    query_tokens = _tokenize(query)
    if not query_tokens:
        return []

    scored: list[dict] = []

    for doc in documents:
        chunks = _chunk_text(doc["content"])
        for i, chunk in enumerate(chunks):
            chunk_tokens = _tokenize(chunk)
            if not chunk_tokens:
                continue
            overlap = query_tokens & chunk_tokens
            if not overlap:
                continue
            score = len(overlap) / len(query_tokens)

            snippet = chunk
            if len(snippet) > 120:
                snippet = snippet[:120] + "..."

            scored.append(
                {
                    "document_id": doc["id"],
                    "title": doc["title"],
                    "snippet": snippet,
                    "score": round(score, 4),
                    "chunk_index": i,
                }
            )

    scored.sort(key=lambda x: (-x["score"], x["document_id"]))
    return scored[:top_k]
