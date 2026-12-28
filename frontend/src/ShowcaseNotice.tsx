import { useEffect, useState } from "react";
import { loadRecording, type Recording } from "./replay";

const REPO = "https://github.com/Asidual/ai-act-navigator";

/** Says that this page replays recorded answers, when they were recorded and on what. */
export default function ShowcaseNotice() {
  const [recording, setRecording] = useState<Recording | null>(null);
  useEffect(() => {
    loadRecording().then(setRecording).catch(() => undefined);
  }, []);
  return (
    <aside className="showcase-notice" aria-label="About this page">
      <p>
        <strong>Recorded, not live.</strong> A cited-answer assistant over the EU AI Act that runs entirely on a
        laptop. These are its real answers, unedited, replayed at the speed they were produced
        {recording ? ` on ${recording.recorded_at.slice(0, 10)} (${recording.machine})` : ""}.
      </p>
      <a href={REPO}>Code and measurements on GitHub</a>
    </aside>
  );
}
