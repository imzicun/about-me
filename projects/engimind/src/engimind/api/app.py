from fastapi import FastAPI

from engimind import __version__
from engimind.config import Settings, get_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    app = FastAPI(title="EngiMind API", version=__version__, description="Evidence-grounded engineering intelligence.")
    app.state.settings = settings or get_settings()

    @app.get("/health", tags=["system"])
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "engimind", "version": __version__}

    return app


app = create_app()
