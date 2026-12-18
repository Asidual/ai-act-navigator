import threading
from contextlib import asynccontextmanager

from fastapi import FastAPI

from navigator.api.routes_ask import router as ask_router
from navigator.api.routes_search import router as search_router
from navigator.api.routes_system import router as system_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Start loading the models in the background (`api_preload`), so the first question
    does not wait for them; the API serves requests meanwhile."""
    from navigator.api import preload
    from navigator.config import get_settings

    if get_settings().api_preload:
        threading.Thread(target=preload.preload, name="navigator-preload", daemon=True).start()
    yield


app = FastAPI(
    lifespan=lifespan,
    title="AI Act Navigator",
    version="0.1.0",
    description="Cited answers over EU AI and data regulation. Informational, not legal advice.",
)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(search_router)
app.include_router(ask_router)
app.include_router(system_router)
