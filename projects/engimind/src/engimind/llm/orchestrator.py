from uuid import uuid4

from engimind.llm.prompts import SYSTEM_PROMPT, build_user_prompt
from engimind.retrieval.citations import build_citations
from engimind.schemas.chat import ChatResponse


class AnswerOrchestrator:
    def __init__(self, retriever, llm_provider, *, minimum_results: int = 1):
        self.retriever = retriever
        self.llm_provider = llm_provider
        self.minimum_results = minimum_results

    def answer(self, question: str, collection_id: str, limit: int = 5) -> ChatResponse:
        trace_id = str(uuid4())
        retrieved = self.retriever.search(collection_id, question, limit=limit)
        chunks = [
            item["chunk"]
            for item in retrieved
            if item.get("chunk") is not None
        ]
        if len(chunks) < self.minimum_results:
            return ChatResponse(
                answer=(
                    "I cannot answer this from the documents currently available "
                    "in this collection. Please add a relevant source or clarify "
                    "which document contains the information."
                ),
                citations=[],
                answer_status="abstained",
                trace_id=trace_id,
            )

        prompt_evidence = [{"chunk": chunk} for chunk in chunks]
        answer = self.llm_provider.generate(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=build_user_prompt(question, prompt_evidence),
        )
        citations = build_citations(chunks)
        return ChatResponse(
            answer=answer,
            citations=citations,
            answer_status="grounded" if citations else "abstained",
            trace_id=trace_id,
        )
