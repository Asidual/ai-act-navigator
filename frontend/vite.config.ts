import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

// The dev server forwards API calls to FastAPI (uv run uvicorn navigator.api.main:app).
const api = "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/v1": api, "/health": api } },
  test: { environment: "node" },
});
