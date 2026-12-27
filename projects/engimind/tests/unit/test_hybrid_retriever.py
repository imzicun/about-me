from engimind.retrieval.hybrid import HybridRetriever
from engimind.schemas.documents import DocumentChunk


def chunk(identifier, text):
    return DocumentChunk(
        chunk_id=identifier, document_id="doc", filename="manual.txt",
        text=text, page_number=None, ordinal=0, collection_id="student:demo",
    )


class Embeddings:
    def embed_query(self, query):
        return [0.1, 0.2]


class VectorStore:
    def search(self, vector, limit=5, collection_id=None):
        return [{"payload": chunk("vector-hit", "motor control").model_dump(), "score": 0.9}]


class LexicalIndex:
    def search(self, collection_id, query, limit=5):
        return [
            {
                "chunk": chunk("lexical-hit", "motor control"),
                "score": 1.0,
                "retrieval_method": "lexical",
            }
        ]


def test_hybrid_retriever_combines_vector_and_lexical_candidates():
    retriever = HybridRetriever(LexicalIndex(), VectorStore(), Embeddings())
    results = retriever.search("student:demo", "motor control")
    assert {item["chunk"].chunk_id for item in results} == {"vector-hit", "lexical-hit"}
