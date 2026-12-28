import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import "./styles.css";
import "./demo.css";
import "./showcase.css";
import { installReplay, SHOWCASE } from "./replay";

if (SHOWCASE) installReplay(); // no API behind the static showcase: recorded files answer

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
