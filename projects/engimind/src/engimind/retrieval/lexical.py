import re
from collections import Counter

from engimind.schemas.documents import DocumentChunk


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9_]+", text.casefold())


class LexicalRetriever:
    """Small in-process BM25-style retriever for a single collection."""

    def __init__(self, chunks: list[DocumentChunk], k1: float = 1.5, b: float = 0.75):
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.tokens = [_tokens(chunk.text) for chunk in chunks]
        self.lengths = [len(tokens) for tokens in self.tokens]
        self.average_length = sum(self.lengths) / max(len(self.lengths), 1)
        self.document_frequency: Counter[str] = Counter()
        for tokens in self.tokens:
            self.document_frequency.update(set(tokens))

    def search(self, query: str, limit: int = 5) -> list[dict[str, object]]:
        if not 1 <= limit <= 100:
            raise ValueError("limit must be between 1 and 100")
        query_terms = set(_tokens(query))
        if not query_terms or not self.chunks:
            return []
        count = len(self.chunks)
        scored = []
        for index, tokens in enumerate(self.tokens):
            frequencies = Counter(tokens)
            score = 0.0
            for term in query_terms:
                frequency = frequencies[term]
                if not frequency:
                    continue
                df = self.document_frequency[term]
                inverse = max(
                    0.0,
                    __import__("math").log(1 + (count - df + 0.5) / (df + 0.5)),
                )
                denominator = frequency + self.k1 * (
                    1 - self.b + self.b * self.lengths[index] / max(self.average_length, 1)
                )
                score += inverse * frequency * (self.k1 + 1) / denominator
            if score > 0:
                scored.append((score, self.chunks[index]))
        scored.sort(key=lambda item: (-item[0], item[1].chunk_id))
        return [
            {"chunk": chunk, "score": score, "retrieval_method": "lexical"}
            for score, chunk in scored[:limit]
        ]
