from fastapi import FastAPI

from engimind import __version__
from engimind.api.routes.chat import router as chat_router
from engimind.api.routes.documents import router as documents_router
from engimind.config import Settings, get_settings
from engimind.llm.orchestrator import AnswerOrchestrator
from engimind.llm.provider import OpenAICompatibleProvider
from engimind.storage.sqlite_index import SQLiteDocumentIndex


def create_app(
    settings: Settings | None = None,
    orchestrator=None,
    document_index=None,
) -> FastAPI:
    configured = settings or get_settings()
    index = document_index or SQLiteDocumentIndex(
        configured.data_dir / "engimind.sqlite3"
    )
    if orchestrator is None and configured.llm_base_url and configured.llm_model:
        orchestrator = AnswerOrchestrator(
            index,
            OpenAICompatibleProvider(configured),
        )

    app = FastAPI(
        title="EngiMind API",
        version=__version__,
        description="Evidence-grounded engineering intelligence.",
    )
    app.state.settings = configured
    app.state.orchestrator = orchestrator
    app.state.document_index = index
    app.include_router(documents_router)
    app.include_router(chat_router)

    @app.get("/health", tags=["system"])
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "engimind", "version": __version__}

    return app


app = create_app()
