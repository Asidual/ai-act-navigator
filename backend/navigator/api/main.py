from fastapi import FastAPI

from navigator.api.routes_ask import router as ask_router
from navigator.api.routes_search import router as search_router
from navigator.api.routes_system import router as system_router

app = FastAPI(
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
