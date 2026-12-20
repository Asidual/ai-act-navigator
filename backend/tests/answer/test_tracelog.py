import json
import threading

from navigator.answer.tracelog import TraceLog, prompt_sha


def test_trace_log_appends_one_json_line_per_record(tmp_path):
    log = TraceLog(tmp_path / "logs" / "traces.jsonl")  # the folder is created
    log.write({"id": "a", "question": "Chi è il fornitore?"})
    log.write({"id": "b"})
    lines = (tmp_path / "logs" / "traces.jsonl").read_text(encoding="utf-8").splitlines()
    assert [json.loads(line)["id"] for line in lines] == ["a", "b"]
    assert "Chi è il fornitore?" in lines[0]  # UTF-8, not escaped


def test_trace_log_lines_never_interleave_across_threads(tmp_path):
    log = TraceLog(tmp_path / "traces.jsonl")
    big = "x" * 20_000

    def writer(n):
        for i in range(25):
            log.write({"id": f"{n}-{i}", "pad": big})

    threads = [threading.Thread(target=writer, args=(n,)) for n in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    lines = (tmp_path / "traces.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 100 and all(json.loads(line)["pad"] == big for line in lines)


def test_prompt_sha_names_the_answer_prompt_version():
    sha = prompt_sha()
    assert len(sha) == 12 and int(sha, 16) >= 0
    assert prompt_sha() == sha  # stable for the same prompt text
