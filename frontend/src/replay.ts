// The static showcase (`npm run build:showcase`): there is no API behind the page, so a
// replay answers the UI's /v1 calls from files recorded by `navigator showcase record`.
// The recorded Server-Sent Events are sent again unchanged, at the pace they arrived.

export const SHOWCASE = import.meta.env.MODE === "showcase";

export interface RecordedEvent {
  t: number; // ms since the question was sent, as received by the recorder
  event: string;
  data: unknown;
}

export interface Session {
  id: string; // the scenario
  question: string;
  lang: string;
  faults: string[];
  recorded_at: string;
  events: RecordedEvent[];
}

export interface Recording {
  recorded_at: string;
  commit: string;
  machine: string;
  sessions: { id: string; question: string; lang: string; faults: string[] }[];
  provisions: string[]; // "aia/art_50" in English and Italian
}

const sameFaults = (a: string[], b: string[]) => [...a].sort().join() === [...b].sort().join();

/** The recorded session that answers a question, or null. */
export function findSession(
  recording: Recording,
  body: { question: string; lang: string; faults?: string[] },
): string | null {
  const found = recording.sessions.find(
    (s) => s.question === body.question && s.lang === body.lang && sameFaults(s.faults, body.faults ?? []),
  );
  return found?.id ?? null;
}

let release: (() => void) | null = null;

/** Send the rest of the running replay at once. */
export function skipWait(): void {
  release?.();
}

/** The recorded events as an SSE body: each one after its recorded delay, or all at once
 * after `skipWait()`. Aborting (a new question) ends the stream. */
export function replayStream(events: RecordedEvent[], signal?: AbortSignal | null): ReadableStream<Uint8Array<ArrayBuffer>> {
  const encoder = new TextEncoder();
  let timer: ReturnType<typeof setTimeout> | undefined;
  let ended = false;
  return new ReadableStream({
    start(controller) {
      const started = performance.now();
      let next = 0;
      let skipped = false;
      const finish = (close: () => void) => {
        if (ended) return;
        ended = true;
        clearTimeout(timer);
        if (release === skip) release = null;
        close();
      };
      const pump = () => {
        if (ended) return;
        const elapsed = performance.now() - started;
        while (next < events.length && (skipped || events[next].t <= elapsed)) {
          const { event, data } = events[next++];
          controller.enqueue(encoder.encode(`event: ${event}\ndata: ${JSON.stringify(data)}\n\n`));
        }
        if (next === events.length) finish(() => controller.close());
        else timer = setTimeout(pump, events[next].t - elapsed);
      };
      const skip = () => {
        skipped = true;
        clearTimeout(timer);
        pump();
      };
      release = skip;
      signal?.addEventListener("abort", () =>
        finish(() => controller.error(new DOMException("Aborted", "AbortError"))),
      );
      pump();
    },
    cancel() {
      ended = true;
      clearTimeout(timer);
    },
  });
}

/** The recorded file that answers a GET, relative to the page; null when none does. */
export function recordedFile(url: string): string | null {
  const [path, query = ""] = url.split("?");
  if (path === "/v1/system") return "system.json";
  if (path === "/v1/demo/scenarios") return "scenarios.json";
  if (path.startsWith("/v1/provision/")) {
    const id = path.slice("/v1/provision/".length).split("/").map(decodeURIComponent).join("_");
    return `provisions/${id}.${new URLSearchParams(query).get("lang") ?? "en"}.json`;
  }
  return null;
}

let recording: Promise<Recording> | null = null;
const load = async <T>(fetcher: typeof fetch, file: string): Promise<T> => {
  const response = await fetcher(file);
  if (!response.ok) throw new Error(`${file}: HTTP ${response.status}`);
  return (await response.json()) as T;
};

/** What was recorded, when and on which commit. */
export function loadRecording(fetcher: typeof fetch = fetch): Promise<Recording> {
  recording ??= load<Recording>(fetcher, "recording.json");
  return recording;
}

const notRecorded = () =>
  new Response(JSON.stringify({ detail: "Not recorded for this showcase." }), {
    status: 404,
    headers: { "Content-Type": "application/json" },
  });

/** Answer the UI's /v1 calls from the recorded files; everything else goes to the network. */
export function installReplay(): void {
  const network = window.fetch.bind(window);
  window.fetch = async (input, init) => {
    const url = typeof input === "string" ? input : input instanceof URL ? input.href : input.url;
    if (!url.startsWith("/v1/")) return network(input, init);
    if (url === "/v1/ask") {
      const id = findSession(await loadRecording(network), JSON.parse(String(init?.body)));
      if (id === null) return notRecorded();
      const session = await load<Session>(network, `sessions/${id}.json`);
      return new Response(replayStream(session.events, init?.signal), {
        headers: { "Content-Type": "text/event-stream" },
      });
    }
    const file = recordedFile(url);
    return file === null ? notRecorded() : network(file, init);
  };
}
