import hmac

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from engimind import __version__
from engimind.api.routes.analysis import router as analysis_router
from engimind.api.routes.chat import router as chat_router
from engimind.api.routes.conversations import router as conversations_router
from engimind.api.routes.documents import router as documents_router
from engimind.api.routes.tools import router as tools_router
from engimind.config import Settings, get_settings
from engimind.llm.orchestrator import AnswerOrchestrator
from engimind.llm.provider import OpenAICompatibleProvider
from engimind.retrieval.embeddings import FastEmbedProvider
from engimind.retrieval.hybrid import HybridRetriever
from engimind.retrieval.qdrant_store import QdrantStore
from engimind.storage.conversations import SQLiteConversationStore
from engimind.storage.sqlite_index import SQLiteDocumentIndex
from engimind.tools.circuits import voltage_divider
from engimind.tools.control import analyse_first_order_system
from engimind.tools.data_analysis import describe_numeric_data
from engimind.tools.registry import ToolRegistry
from engimind.tools.signal import analyse_signal


def create_app(
    settings: Settings | None = None,
    orchestrator=None,
    document_index=None,
    tool_registry=None,
    conversation_store=None,
    vector_store=None,
    embedding_provider=None,
) -> FastAPI:
    configured = settings or get_settings()
    api_key_value = (
        configured.api_key.get_secret_value().strip() if configured.api_key else ""
    )
    if configured.environment.lower() == "production" and not api_key_value:
        raise ValueError("ENGIMIND_API_KEY must be configured in production")
    index = document_index or SQLiteDocumentIndex(
        configured.data_dir / "engimind.sqlite3"
    )
    history = conversation_store or SQLiteConversationStore(
        configured.data_dir / "engimind.sqlite3"
    )

    vectors = vector_store
    embeddings = embedding_provider
    if vectors is None and configured.vector_search_enabled:
        vectors = QdrantStore(
            configured.qdrant_url,
            configured.qdrant_collection,
            vector_size=configured.embedding_dimensions,
        )
    if embeddings is None and configured.vector_search_enabled:
        embeddings = FastEmbedProvider(configured.embedding_model)

    retriever = index
    if vectors is not None and embeddings is not None:
        retriever = HybridRetriever(index, vectors, embeddings)

    if orchestrator is None and configured.llm_base_url and configured.llm_model:
        orchestrator = AnswerOrchestrator(
            retriever,
            OpenAICompatibleProvider(configured),
        )

    registry = tool_registry or ToolRegistry()
    if tool_registry is None:
        registry.register("voltage_divider", voltage_divider)
        registry.register("first_order_step_response", analyse_first_order_system)
        registry.register("signal_analysis", analyse_signal)
        registry.register("describe_numeric_data", describe_numeric_data)

    app = FastAPI(
        title="EngiMind API",
        version=__version__,
        description="Evidence-grounded engineering intelligence.",
    )
    app.state.settings = configured

    @app.middleware("http")
    async def require_api_key(request: Request, call_next):
        public_paths = {"/health", "/docs", "/openapi.json", "/redoc"}
        if request.url.path in public_paths or not api_key_value:
            return await call_next(request)
        supplied = request.headers.get("x-api-key", "")
        expected = api_key_value
        if not supplied or not hmac.compare_digest(supplied, expected):
            return JSONResponse(
                status_code=401,
                content={"detail": "A valid API key is required"},
                headers={"WWW-Authenticate": "ApiKey"},
            )
        return await call_next(request)
    app.state.orchestrator = orchestrator
    app.state.document_index = index
    app.state.vector_store = vectors
    app.state.embedding_provider = embeddings
    app.state.retriever = retriever
    app.state.tool_registry = registry
    app.state.conversation_store = history
    app.include_router(documents_router)
    app.include_router(analysis_router)
    app.include_router(chat_router)
    app.include_router(conversations_router)
    app.include_router(tools_router)

    @app.get("/health", tags=["system"])
    def health() -> dict[str, str]:
        vector_status = (
            "enabled" if vectors is not None and embeddings is not None else "disabled"
        )
        return {
            "status": "ok",
            "service": "engimind",
            "version": __version__,
            "vector_search": vector_status,
        }

    return app


app = create_app()
