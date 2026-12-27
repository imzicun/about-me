from fastapi import FastAPI

from engimind import __version__
from engimind.api.routes.chat import router as chat_router
from engimind.api.routes.documents import router as documents_router
from engimind.config import Settings, get_settings
from engimind.storage.sqlite_index import SQLiteDocumentIndex


def create_app(
    settings: Settings | None = None,
    orchestrator=None,
    document_index=None,
) -> FastAPI:
    app = FastAPI(
        title="EngiMind API",
        version=__version__,
        description="Evidence-grounded engineering intelligence.",
    )
    app.state.settings = settings or get_settings()
    app.state.orchestrator = orchestrator
    app.state.document_index = document_index or SQLiteDocumentIndex(
        app.state.settings.data_dir / "engimind.sqlite3"
    )
    app.include_router(documents_router)
    app.include_router(chat_router)

    @app.get("/health", tags=["system"])
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "engimind", "version": __version__}

    return app


app = create_app()
