from fastapi import FastAPI

from engimind import __version__
from engimind.api.routes.chat import router as chat_router
from engimind.api.routes.documents import router as documents_router
from engimind.api.routes.tools import router as tools_router
from engimind.config import Settings, get_settings
from engimind.llm.orchestrator import AnswerOrchestrator
from engimind.llm.provider import OpenAICompatibleProvider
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
) -> FastAPI:
    configured = settings or get_settings()
    index = document_index or SQLiteDocumentIndex(
        configured.data_dir / "engimind.sqlite3"
    )
    history = conversation_store or SQLiteConversationStore(
        configured.data_dir / "engimind.sqlite3"
    )
    if orchestrator is None and configured.llm_base_url and configured.llm_model:
        orchestrator = AnswerOrchestrator(
            index,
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
    app.state.orchestrator = orchestrator
    app.state.document_index = index
    app.state.tool_registry = registry
    app.state.conversation_store = history
    app.include_router(documents_router)
    app.include_router(chat_router)
    app.include_router(tools_router)

    @app.get("/health", tags=["system"])
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "engimind", "version": __version__}

    return app


app = create_app()
