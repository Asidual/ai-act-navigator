from fastapi import FastAPI

app = FastAPI(
    title="AI Act Navigator",
    version="0.1.0",
    description="Cited answers over EU AI and data regulation. Informational, not legal advice.",
)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}
