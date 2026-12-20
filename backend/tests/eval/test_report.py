from navigator.eval.report import SYNTHETIC_NOTE, render_report, write_report
from navigator.eval.retrieval import EvalRun


def run(split="dev", mode="hybrid", recall5=0.8123):
    return EvalRun(
        meta={"split": split, "fast": False, "embedder": "e5-base", "reranker": "none",
              "mode": mode, "candidates": 50, "golden_sha256": "abcdef1234", "git_sha": "1234567"},
        metrics={"n": 30, "recall@1": 0.5, "recall@3": 0.7, "recall@5": recall5, "recall@8": 0.9,
                 "mrr": 0.61},
        latency_ms={"total": {"p50": 120.5, "p95": 300.0}},
    )  # fmt: skip


def test_report_has_one_row_per_run_grouped_by_split():
    text = render_report({"dev-e5-hybrid": run(), "test-e5-hybrid": run(split="test")}, notes="")
    assert "## dev" in text and "## test" in text
    assert text.index("## dev") < text.index("dev-e5-hybrid") < text.index("## test")
    assert "| 0.812 |" in text and "| 120 |" in text


def test_report_without_runs_says_so():
    assert "No runs yet" in render_report({}, notes="")


def test_write_report_creates_missing_folder(tmp_path):
    out = write_report(tmp_path / "results")
    assert "No runs yet" in out.read_text(encoding="utf-8")


def test_write_report_keeps_notes_and_reads_json(tmp_path):
    (tmp_path / "dev-e5-dense.json").write_text(run(mode="dense").model_dump_json())
    (tmp_path / "notes.md").write_text("Chose e5-base because it is faster.\n")
    write_report(tmp_path)
    text = (tmp_path / "README.md").read_text(encoding="utf-8")
    assert "dev-e5-dense" in text and "Chose e5-base" in text


def test_report_shows_contextual_index():
    ctx = run()
    ctx.meta["index_model"] = "e5-base+ctx"
    assert "| e5-base+ctx |" in render_report({"dev-ctx": ctx}, notes="")


def test_report_marks_runs_on_unfrozen_golden_set():
    draft = run()
    draft.meta["golden_frozen"] = False
    text = render_report({"dev-draft": draft, "dev-final": run()}, notes="")
    assert "| dev-draft (not final) |" in text
    assert "| dev-final |" in text
    assert "(not final): the golden set was not frozen" in text


def test_report_says_synthetic():
    assert SYNTHETIC_NOTE in render_report({}, "", synthetic=True)
    assert SYNTHETIC_NOTE not in render_report({}, "")


def test_write_report_reads_frozen_flag(tmp_path):
    (tmp_path / "golden").mkdir()
    (tmp_path / "golden" / "FROZEN.json").write_text('{"human_reviewed": false}')
    out = write_report(tmp_path / "results")
    assert SYNTHETIC_NOTE in out.read_text(encoding="utf-8")


def answer_run():
    from navigator.eval.answers import AnswerRun

    row = {"threshold": 0.05, "n": 63, "abstain_on_unanswerable": 0.769,
           "answer_on_answerable": 0.92, "balanced": 0.845, "citation_valid_rate": 0.98,
           "citation_precision": 0.71, "citation_recall": 0.66, "latency_p50_ms": 19500.0,
           "latency_p95_ms": 31000.0}  # fmt: skip
    gate_off = {**row, "threshold": 0.0, "abstain_on_unanswerable": 0.5}
    return AnswerRun(
        meta={
            "split": "dev",
            "model": "ollama_chat/gemma4:26b",
            "candidates": 50,
            "golden_sha256": "abcdef1234",
            "git_sha": "1234567",
        },  # fmt: skip
        threshold=0.05,
        metrics=row,
        sweep=[gate_off, row],
    )


def test_report_has_an_answers_table_at_the_chosen_threshold():
    text = render_report({}, notes="", answers={"dev-gemma4-26b-c50": answer_run()})
    assert "## Answers" in text
    assert "dev-gemma4-26b-c50" in text and "gemma4:26b" in text
    assert "| 0.05 |" in text and "| 0.769 |" in text and "| 19.5 |" in text
    assert "| 0.500 |" not in text  # the gate-off row is not the reported one


def test_write_report_reads_answer_runs(tmp_path):
    (tmp_path / "answers").mkdir()
    (tmp_path / "answers" / "dev-gemma4.json").write_text(answer_run().model_dump_json())
    write_report(tmp_path)
    assert "dev-gemma4" in (tmp_path / "README.md").read_text(encoding="utf-8")


def test_report_shows_runs_made_with_uncommitted_code():
    dirty = answer_run()
    dirty.meta["git_sha"] = "9c7a68725104a9e09cc5d199b0be482a6ef4716c-dirty"
    retrieval = run()
    retrieval.meta["git_sha"] = "9c7a68725104a9e09cc5d199b0be482a6ef4716c-dirty"
    text = render_report({"dev-x": retrieval}, notes="", answers={"dev-a": dirty})
    assert text.count("| 9c7a687-dirty |") == 2


def test_report_marks_graded_runs_and_partial_answers():
    graded = answer_run()
    graded.meta["grade"] = True
    graded.metrics["abstain_or_partial_on_unanswerable"] = 0.923
    text = render_report({}, notes="", answers={"dev-g": graded})
    assert "gemma4:26b + source check" in text
    assert "| 0.923 |" in text


def run_with_items(recalls, index_model="e5-base", split="test"):
    from navigator.eval.retrieval import ItemResult

    r = run(split=split, mode="hybrid_rerank")
    r.meta["index_model"] = index_model
    r.items = [
        ItemResult(id=f"q{n}", lang="en", type="factual", expected=["aia/art_1"], hits=[],
                   first_rank=1 if v else None, recall={"recall@5": v}, rr=v, timings_ms={})
        for n, v in enumerate(recalls)
    ]  # fmt: skip
    return r


def answer_run_with_items(outcomes, grade="off"):
    from navigator.eval.answers import AnswerItemResult

    a = answer_run()
    a.meta.update(split="test", grade=grade)
    a.threshold = 0.0
    a.items = [
        AnswerItemResult(id=f"q{n}", lang="en", type=t, question="?",
                         expected=[] if t == "unanswerable" else ["aia/art_1"],
                         answer="", abstained=abstained,
                         reason="no_relevant_source" if abstained else "answered",
                         top_relevance=0.9, cited=[] if abstained else ["aia/art_1"],
                         retried=False, timings_ms={})
        for n, (t, abstained) in enumerate(outcomes)
    ]  # fmt: skip
    return a


def test_report_gives_95_percent_intervals():
    text = render_report({"test-r": run_with_items([1.0, 0.0, 1.0, 1.0])}, notes="",
                         answers={"test-a": answer_run_with_items(
                             [("unanswerable", True), ("unanswerable", False),
                              ("factual", False), ("factual", False)])})  # fmt: skip
    assert "## How sure" in text
    section = text[text.index("## How sure") :]
    assert "test-r" in section and "0.750 (" in section  # recall@5 with its interval
    assert "1 of 2 (0.095–0.905)" in section  # unanswerable refused, Wilson


def test_report_compares_paired_runs_item_by_item():
    plain = run_with_items([1.0, 0.0, 1.0, 0.0])
    ctx = run_with_items([1.0, 1.0, 1.0, 0.0], index_model="e5-base+ctx")
    off = answer_run_with_items([("unanswerable", True), ("factual", False), ("factual", False)])
    graded = answer_run_with_items(
        [("unanswerable", True), ("factual", True), ("factual", False)], grade="filter"
    )
    text = render_report({"test-plain": plain, "test-ctx": ctx}, notes="",
                         answers={"test-off": off, "test-filter": graded})  # fmt: skip
    section = text[text.index("## How sure") :]
    assert "test-ctx vs test-plain" in section and "+0.250" in section
    assert "test-filter vs test-off" in section
    assert "| 0 | 1 | 1.000 |" in section  # right only in filter: 0; only in off: 1; p


def test_answer_outcomes_match_the_metrics():
    from navigator.eval.answers import answer_metrics, answer_outcomes

    items = answer_run_with_items(
        [("unanswerable", True), ("unanswerable", False), ("factual", False), ("recital", True)]
    ).items
    out = answer_outcomes(items, 0.0)
    m = answer_metrics(items, 0.0)
    assert sum(out["refused_unanswerable"].values()) / 2 == m["abstain_on_unanswerable"]
    assert sum(out["answered_answerable"].values()) / 2 == m["answer_on_answerable"]
    assert (
        sum(out["citation_recall"].values()) / len(out["citation_recall"]) == m["citation_recall"]
    )


def test_report_summarises_complete_review_sheets(tmp_path):
    from navigator.eval.answers import AnswerItemResult, AnswerRun
    from navigator.eval.review import render_sheet

    def item(id, cited):
        return AnswerItemResult(id=id, lang="en", type="factual", question="Q?",
                                expected=["aia/art_1"], answer="A [1].", abstained=False,
                                reason="answered", top_relevance=0.9, cited=[cited],
                                retried=False, timings_ms={})  # fmt: skip

    items = [item("qa-1", "aia/art_1"), item("qa-2", "aia/art_9")]
    answers = tmp_path / "results" / "answers"
    answers.mkdir(parents=True)
    (answers / "test-x.json").write_text(
        AnswerRun(meta={"split": "test"}, items=items, metrics={}, sweep=[]).model_dump_json()
    )
    review = tmp_path / "review"
    review.mkdir()
    blank = render_sheet(items, lambda p, lang: "text", name="test-x")
    (review / "test-x.md").write_text(blank, encoding="utf-8")  # not filled in: ignored
    filled = blank.replace("# Answer review: ", "# Answer review (labels by agents): ", 1)
    for label in ("correct and complete", "yes", "right"):
        filled = filled.replace(f"- [ ] {label}\n", f"- [x] {label}\n")
    (review / "test-x.agents.md").write_text(filled, encoding="utf-8")
    text = write_report(tmp_path / "results").read_text(encoding="utf-8")
    assert "## Answer review" in text
    assert "test-x.agents.md" in text and "labels by agents" in text
    assert "| control | 1 | 1 |" in text
    assert "| cites none of the expected | 1 | 1 |" in text
    assert "`test-x.md`" not in text


def judge_setup(tmp_path, judge_verdicts):
    """A run of 4 answers, a review sheet labelling them all, and a judge run."""
    from navigator.eval.answers import AnswerItemResult, AnswerRun
    from navigator.eval.judge import JudgedSentence, JudgeItem, JudgeRun
    from navigator.eval.review import render_sheet

    items = [AnswerItemResult(id=f"qa-{k}", lang="en", type="factual", question="Q?",
                              expected=["aia/art_1"], answer="A [1].", abstained=False,
                              reason="answered", top_relevance=0.9, cited=["aia/art_1"],
                              retried=False, timings_ms={}) for k in range(4)]  # fmt: skip
    answers = tmp_path / "results" / "answers"
    answers.mkdir(parents=True)
    (answers / "test-x.json").write_text(AnswerRun(items=items).model_dump_json())
    sheet = render_sheet(items, lambda p, lang: "text", name="test-x")
    ticks = [("correct and complete", "yes"), ("wrong", "yes"),
             ("correct and complete", "no, a sentence says something its cited passage does not"),
             ("wrong", "no, a sentence says something its cited passage does not")]  # fmt: skip
    blocks = sheet.split("<!-- id: ")
    for k, (answer, supported) in enumerate(ticks, start=1):
        for label in (answer, supported, "right"):
            blocks[k] = blocks[k].replace(f"- [ ] {label}\n", f"- [x] {label}\n", 1)
    review = tmp_path / "review"
    review.mkdir()
    (review / "test-x.agents.md").write_text("<!-- id: ".join(blocks), encoding="utf-8")
    judged = [JudgeItem(id=f"qa-{k}", lang="en", type="factual", answer=a,
                        sentences=[JudgedSentence(text="A [1].", cites=[1], verdict=s)],
                        supported=s) for k, (a, s) in enumerate(judge_verdicts)]  # fmt: skip
    run = JudgeRun(meta={"model": "ollama_chat/qwen3:30b", "prompt_sha": "abc"}, items=judged,
                   metrics={"n": 4, "unreadable": 0, "correct": 0.5, "correct_or_incomplete": 0.5,
                            "faithful_answers": 0.5, "faithful_sentences": 0.5})  # fmt: skip
    (tmp_path / "results" / "judge").mkdir()
    (tmp_path / "results" / "judge" / "test-x.json").write_text(run.model_dump_json())
    return write_report(tmp_path / "results").read_text(encoding="utf-8")


def test_report_gives_the_judge_numbers_once_it_agrees_with_a_review_sheet(tmp_path):
    agrees = [("correct", "yes"), ("wrong", "yes"), ("correct", "no"), ("wrong", "no")]
    text = judge_setup(tmp_path, agrees)
    assert "## Answer judge" in text
    assert "| test-x | test-x.agents.md | 4 | 1.000 | 1.000 | 1.000 | 1.000 | yes |" in text
    assert "| test-x | qwen3:30b | 4 | 0 | 0.500 |" in text


def test_report_withholds_the_judge_numbers_when_it_disagrees(tmp_path):
    disagrees = [("correct", "yes"), ("correct", "yes"), ("correct", "no"), ("wrong", "yes")]
    text = judge_setup(tmp_path, disagrees)
    assert "| no |" in text
    assert "| test-x | qwen3:30b |" not in text
    assert "withheld" in text


def test_review_sheets_count_against_the_run_as_reviewed_when_it_was_rescored(tmp_path):
    from navigator.eval.answers import AnswerItemResult, AnswerRun
    from navigator.eval.review import render_sheet

    def item(id, expected):
        return AnswerItemResult(id=id, lang="en", type="factual", question="Q?",
                                expected=[expected], answer="A [1].", abstained=False,
                                reason="answered", top_relevance=0.9, cited=["aia/art_1"],
                                retried=False, timings_ms={})  # fmt: skip

    reviewed = [item("qa-1", "aia/art_1"), item("qa-2", "aia/art_1")]
    old = tmp_path / "results" / "golden-v1" / "answers"
    old.mkdir(parents=True)
    (old / "test-x.json").write_text(AnswerRun(items=reviewed).model_dump_json())
    now = tmp_path / "results" / "answers"
    now.mkdir(parents=True)
    rescored = AnswerRun(meta={"rescored_from_golden": "v1sha"}, items=[item("qa-1", "aia/art_9")])
    (now / "test-x.json").write_text(rescored.model_dump_json())  # qa-2 rejected in v2
    review = tmp_path / "review"
    review.mkdir()
    sheet = render_sheet(reviewed, lambda p, lang: "text", name="test-x")
    for label in ("correct and complete", "yes", "right"):
        sheet = sheet.replace(f"- [ ] {label}\n", f"- [x] {label}\n")
    (review / "test-x.md").write_text(sheet, encoding="utf-8")
    text = write_report(tmp_path / "results").read_text(encoding="utf-8")
    assert "| control | 2 | 2 |" in text
    assert "golden-v1" in text


def test_a_sheet_that_names_its_golden_set_counts_against_the_run_scored_on_it(tmp_path):
    from navigator.eval.answers import AnswerItemResult, AnswerRun
    from navigator.eval.review import parse_sheet, render_sheet

    def item(id, expected):
        return AnswerItemResult(id=id, lang="en", type="factual", question="Q?",
                                expected=[expected], answer="A [1].", abstained=False,
                                reason="answered", top_relevance=0.9, cited=["aia/art_1"],
                                retried=False, timings_ms={})  # fmt: skip

    old = tmp_path / "results" / "golden-v1" / "answers"
    old.mkdir(parents=True)
    first = AnswerRun(meta={"golden_sha256": "v1sha"},
                      items=[item("qa-1", "aia/art_1"), item("qa-2", "aia/art_1")])  # fmt: skip
    (old / "dev-x.json").write_text(first.model_dump_json())
    now = tmp_path / "results" / "answers"
    now.mkdir(parents=True)
    current = AnswerRun(meta={"golden_sha256": "v2sha"}, items=[item("qa-1", "aia/art_9")])
    (now / "dev-x.json").write_text(current.model_dump_json())
    review = tmp_path / "review"
    review.mkdir()
    # made after the rescore, from the run on the current golden set
    sheet = render_sheet(current.items, lambda p, lang: "text", name="dev-x", golden_sha="v2sha")
    assert "<!-- golden_sha256: v2sha -->" in sheet
    for label in ("correct and complete", "yes", "right"):
        sheet = sheet.replace(f"- [ ] {label}\n", f"- [x] {label}\n")
    assert parse_sheet(sheet)["qa-1"]["answer"] == "correct"
    (review / "dev-x.md").write_text(sheet, encoding="utf-8")
    text = write_report(tmp_path / "results").read_text(encoding="utf-8")
    assert "answers of `dev-x`" in text
    assert "| cites none of the expected | 1 | 1 |" in text  # v2 labels: art_9 expected


def test_write_report_says_which_golden_version_and_who_audited_it(tmp_path):
    (tmp_path / "golden").mkdir()
    (tmp_path / "golden" / "FROZEN.json").write_text(
        '{"human_reviewed": false, "version": 2, "audit": "eval/golden/audit-v2.jsonl",'
        ' "audited_by": "Claude agents; not a person"}'
    )
    text = write_report(tmp_path / "results").read_text(encoding="utf-8")
    assert SYNTHETIC_NOTE in text
    assert "Golden set v2, audited item by item by Claude agents; not a person" in text
    assert "`eval/golden/audit-v2.jsonl`" in text


def test_a_sheet_counts_against_the_archived_copy_scored_on_its_golden_set(tmp_path):
    from navigator.eval.answers import AnswerItemResult, AnswerRun
    from navigator.eval.review import render_sheet

    def item(id, expected):
        return AnswerItemResult(id=id, lang="en", type="factual", question="Q?",
                                expected=[expected], answer="A [1].", abstained=False,
                                reason="answered", top_relevance=0.9, cited=["aia/art_1"],
                                retried=False, timings_ms={})  # fmt: skip

    def save(folder, sha, items):
        folder.mkdir(parents=True)
        run = AnswerRun(meta={"golden_sha256": sha}, items=items)
        (folder / "dev-x.json").write_text(run.model_dump_json())

    results = tmp_path / "results"
    v1 = [item("qa-1", "aia/art_9"), item("qa-2", "aia/art_9"), item("qa-3", "aia/art_9")]
    v2 = [item("qa-1", "aia/art_1"), item("qa-2", "aia/art_1")]
    save(results / "golden-v1" / "answers", "v1sha", v1)
    save(results / "golden-v2" / "answers", "v2sha", v2)
    save(results / "answers", "v3sha", [item("qa-1", "aia/art_1")])
    review = tmp_path / "review"
    review.mkdir()
    sheet = render_sheet(v2, lambda p, lang: "text", name="dev-x", golden_sha="v2sha")
    for label in ("correct and complete", "yes", "right"):
        sheet = sheet.replace(f"- [ ] {label}\n", f"- [x] {label}\n")
    (review / "dev-x.md").write_text(sheet, encoding="utf-8")
    text = write_report(results).read_text(encoding="utf-8")
    assert "answers of `golden-v2/answers/dev-x`" in text
    assert "| control | 2 | 2 |" in text


def test_report_shows_dash_for_runs_without_marks():
    text = render_report({}, notes="", answers={"dev-gemma4-26b-c50": answer_run()})
    assert "first passages s (p50 / p95)" in text and "first token s (p50 / p95)" in text
    row = next(line for line in text.splitlines() if line.startswith("| dev-gemma4-26b-c50"))
    assert row.count("| – |") == 2


def test_report_shows_first_passages_and_first_token():
    run_ = answer_run()
    run_.metrics.update({"first_passages_p50_ms": 2100.0, "first_passages_p95_ms": 3400.0,
                         "first_token_p50_ms": 4800.0, "first_token_p95_ms": 7000.0})  # fmt: skip
    text = render_report({}, notes="", answers={"dev-a": run_})
    assert "| 2.1 / 3.4 |" in text and "| 4.8 / 7.0 |" in text


def test_report_marks_runs_that_hold_translated_items():
    paired = run_with_items([1.0, 0.0, 1.0, 1.0], split="dev")
    paired.items[2].id, paired.items[3].id = "tr-q0", "tr-q1"
    paired.metrics["n"] = 4
    text = render_report({"dev-pairs": paired, "dev-plain": run()}, notes="")
    assert "| 4 (2 tr.) |" in text  # the results table
    section = text[text.index("## How sure") :]
    assert "| dev-pairs | 4 (2 tr.) |" in section
    assert "| 30 |" in text  # a run without translations keeps its plain count
    assert "(tr.): questions translated from the other language" in text
    assert "(tr.)" not in render_report({"dev-plain": run()}, notes="")
