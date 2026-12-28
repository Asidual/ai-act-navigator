import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

// The dev server forwards API calls to FastAPI (uv run uvicorn navigator.api.main:app);
// NAVIGATOR_API points it at an API on another address (e.g. a second copy on :8010).
declare const process: { env: Record<string, string | undefined> }; // no @types/node here
const api = process.env.NAVIGATOR_API ?? "http://127.0.0.1:8000";

// `--mode showcase`: the static site for GitHub Pages, replaying the files in showcase/.
// Relative paths, because Pages serves it under /<repository>/.
export default defineConfig(({ mode }) => ({
  plugins: [react()],
  ...(mode === "showcase"
    ? { base: "./", publicDir: "showcase", build: { outDir: "dist-showcase" } }
    : {}),
  server: { proxy: { "/v1": api, "/health": api } },
  test: { environment: "node" },
}));
