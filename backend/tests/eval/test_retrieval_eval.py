from navigator.eval.retrieval import ItemResult, run_retrieval_eval, select_items
from navigator.golden.schema import GoldenItem
from navigator.retrieval.search import Hit, SearchResult


def item(
    n: int, lang="en", type_="factual", status="approved", expected=None, fast=False, pair=None
):
    return GoldenItem(
        id=f"qa-{n:04d}", lang=lang, question=f"question {n}", type=type_,
        expected_provisions=[] if type_ == "unanswerable" else (expected or ["aia/art_6/par_2"]),
        origin="hand", status=status, split="test", fast=fast, pair=pair,
    )  # fmt: skip


class FakeRetriever:
    """Returns fixed provision ids per question; records the calls."""

    def __init__(self, answers: dict[str, list[str]]):
        self.answers = answers
        self.calls = []

    def search(self, query, lang, mode="hybrid_rerank", k=8, candidates=50, **options):
        self.calls.append((query, lang, mode, k, candidates))
        self.options = options
        pids = self.answers.get(query, [])[:k]
        hits = [
            Hit(chunk_id=f"{p}#{lang}", provision_id=p, heading="", text="", score=1.0, rank=i,
                passage="x" * (10 * i))
            for i, p in enumerate(pids, start=1)
        ]  # fmt: skip
        return SearchResult(hits=hits, timings_ms={"embed": 10.0, "dense": 5.0})


def test_only_approved_answerable_items_are_scored():
    items = [
        item(1),
        item(2, status="contested"),
        item(3, status="draft"),
        item(4, status="rejected"),
        item(5, type_="unanswerable"),
    ]
    retriever = FakeRetriever({"question 1": ["aia/art_6/par_2"]})
    result = run_retrieval_eval(items, retriever, "hybrid", ks=(1, 3))
    assert [r.id for r in result.items] == ["qa-0001"]
    assert result.contested == ["qa-0002"]
    assert result.metrics["n"] == 1
    assert retriever.calls == [("question 1", "en", "hybrid", 3, 50)]


def test_aggregates_by_lang_and_type():
    items = [
        item(1, lang="en"),
        item(2, lang="it", type_="multi_hop", expected=["aia/art_6/par_2", "aia/anx_III"]),
    ]
    retriever = FakeRetriever(
        {"question 1": ["x", "aia/art_6/par_2"], "question 2": ["aia/anx_III/pt_4", "y"]}
    )
    result = run_retrieval_eval(items, retriever, "hybrid", ks=(1, 3))
    assert result.metrics["recall@1"] == 0.25  # (0 + 0.5) / 2
    assert result.metrics["recall@3"] == 0.75  # (1 + 0.5) / 2
    assert result.metrics["mrr"] == 0.75  # (1/2 + 1) / 2
    assert result.by_lang["it"]["recall@3"] == 0.5
    assert result.by_type["factual"]["mrr"] == 0.5
    assert result.items[0].first_rank == 2
    assert result.latency_ms["embed"] == {"p50": 10.0, "p95": 10.0}
    assert result.latency_ms["total"]["p50"] == 15.0


def test_meta_is_recorded():
    result = run_retrieval_eval(
        [item(1)], FakeRetriever({}), "dense", ks=(1,), meta={"golden_sha256": "abc"}
    )
    assert result.meta["golden_sha256"] == "abc"
    assert result.meta["mode"] == "dense"
    assert result.meta["candidates"] == 50
    assert "date" in result.meta and "git_sha" in result.meta


def test_select_items_by_split_and_fast():
    items = [item(1, fast=True), item(2)]
    items[1] = items[1].model_copy(update={"split": "dev"})
    assert [i.id for i in select_items(items, "test", fast=False)] == ["qa-0001"]
    assert [i.id for i in select_items(items, "test", fast=True)] == ["qa-0001"]
    assert select_items(items, "dev", fast=True) == []


def test_partial_chunks_do_not_cover_descendants():
    items = [item(1, expected=["aia/anx_III/pt_4"])]
    retriever = FakeRetriever({"question 1": ["aia/anx_III", "aia/anx_III/pt_4"]})
    result = run_retrieval_eval(items, retriever, "hybrid", ks=(1, 3), partial={"aia/anx_III#en"})
    assert result.metrics["recall@1"] == 0.0
    assert result.items[0].first_rank == 2
    assert result.items[0].partial == [True, False]


def test_rewritten_result_files_do_not_mark_a_run_dirty():
    from navigator.eval.retrieval import is_dirty

    assert is_dirty("") is False
    assert is_dirty(" M eval/results/dev-x.json\n M eval/results/README.md\n") is False
    assert is_dirty(" M eval/results/dev-x.json\n M backend/navigator/eval/answers.py\n") is True


def test_select_items_leaves_out_rejected_items():
    items = [item(1), item(2)]
    items[1] = items[1].model_copy(update={"status": "rejected"})
    assert [i.id for i in select_items(items, "test", fast=False)] == ["qa-0001"]


def test_rescore_uses_stored_hits_with_the_labels_of_a_new_golden_set():
    from navigator.eval.retrieval import rescore

    v1 = [item(1), item(2), item(3), item(4, type_="unanswerable")]
    retriever = FakeRetriever({
        "question 1": ["aia/art_6/par_2"],
        "question 2": ["aia/art_9", "aia/art_6/par_2"],
        "question 3": ["aia/art_6/par_2"],
    })  # fmt: skip
    run = run_retrieval_eval(v1, retriever, "hybrid", ks=(1, 3), meta={"golden_sha256": "old"})
    v2 = [item(1), item(2, expected=["aia/art_9"]), item(3, status="rejected"),
          item(4, expected=["aia/anx_V"])]  # fmt: skip
    new = rescore(run, v2, "new")
    assert [r.id for r in new.items] == ["qa-0001", "qa-0002"]
    assert new.items[1].expected == ["aia/art_9"] and new.items[1].first_rank == 1
    assert new.metrics["n"] == 2 and new.metrics["recall@1"] == 1.0
    assert new.meta["not_retrieved"] == ["qa-0004"]  # answerable in v2, never searched
    assert new.meta["golden_sha256"] == "new" and new.meta["rescored_from_golden"] == "old"
    assert new.latency_ms == run.latency_ms


def test_rescore_drops_stage_ranks_when_the_expected_provisions_change():
    from navigator.eval.retrieval import rescore

    stages = {"rerank": {"aia/art_6/par_2": 1}}
    run = run_retrieval_eval(
        [item(1), item(2)], FakeRetriever({}), "hybrid", ks=(1,), meta={"golden_sha256": "old"}
    )
    run.items = [r.model_copy(update={"stages": stages}) for r in run.items]
    new = rescore(run, [item(1), item(2, expected=["aia/art_9"])], "new")
    assert new.items[0].stages == stages  # same labels: the ranks still hold
    assert new.items[1].stages is None  # ranks of the old provisions: dropped, not kept stale


def test_rescore_file_leaves_a_run_already_on_the_golden_set_alone(tmp_path):
    from navigator.eval.retrieval import EvalRun, rescore_file

    run = run_retrieval_eval([item(1)], FakeRetriever({"question 1": ["x"]}), "hybrid", ks=(1,))
    run.meta.update({"split": "test", "golden_sha256": "old"})
    path = tmp_path / "baseline.json"
    path.write_text(run.model_dump_json(indent=2) + "\n", encoding="utf-8")
    golden = [item(1, expected=["x"])]
    rescore_file(path, golden, "new")
    again = rescore_file(path, golden, "new")  # run twice: the first record stays
    saved = EvalRun.model_validate_json(path.read_text(encoding="utf-8"))
    assert again == saved and saved.meta["rescored_from_golden"] == "old"


TWO = ["aia/art_6/par_2", "aia/anx_III"]


def test_select_items_by_language():
    items = [item(1, lang="en"), item(2, lang="it")]
    assert [i.id for i in select_items(items, "test", fast=False, lang="en")] == ["qa-0001"]
    assert len(select_items(items, "test", fast=False)) == 2


def test_by_pair_groups_multi_hop_items_with_old_ones_as_v1():
    items = [
        item(1),
        item(2, type_="multi_hop", expected=TWO),
        item(3, type_="multi_hop", expected=TWO, pair="same_article"),
    ]
    retriever = FakeRetriever({"question 2": TWO, "question 3": ["aia/anx_III"]})
    result = run_retrieval_eval(items, retriever, "hybrid", ks=(1, 3))
    assert set(result.by_pair) == {"v1", "same_article"}
    assert result.by_pair["v1"]["recall@3"] == 1.0
    assert result.by_pair["same_article"]["recall@3"] == 0.5
    assert result.items[2].pair == "same_article"


def test_chars_at_5_is_the_mean_passage_length():
    retriever = FakeRetriever({"question 1": ["a", "b"], "question 2": ["a", "b", "c", "d"]})
    result = run_retrieval_eval([item(1), item(2)], retriever, "hybrid", ks=(1, 5))
    assert [r.chars5 for r in result.items] == [15.0, 25.0]
    assert result.metrics["chars@5"] == 20.0


def test_options_are_recorded_in_meta_and_passed_on():
    from navigator.retrieval.expand import Expand

    retriever = FakeRetriever({})
    x = Expand(top=3, placement="pin")
    result = run_retrieval_eval(
        [item(1)], retriever, "hybrid_rerank", ks=(1,), meta={"lang": "en"}, expand=x, parent=True
    )
    assert result.meta["expand"] == {"top": 3, "max_added": 20, "placement": "pin"}
    assert result.meta["parent"] is True and result.meta["lang"] == "en"
    assert retriever.options == {"expand": x, "parent": True}
    plain = run_retrieval_eval([item(1)], FakeRetriever({}), "hybrid", ks=(1,))
    assert plain.meta["expand"] is None and plain.meta["parent"] is False


def test_an_old_run_file_without_the_new_fields_loads():
    from navigator.eval.retrieval import EvalRun

    old = (
        '{"meta": {}, "metrics": {"n": 1}, "items": [{"id": "qa-0001", "lang": "en", '
        '"type": "factual", "expected": ["a"], "hits": ["a"], "first_rank": 1, '
        '"recall": {"recall@1": 1.0}, "rr": 1.0, "timings_ms": {}}]}'
    )
    run = EvalRun.model_validate_json(old)
    assert run.by_pair == {} and run.items[0].pair is None and run.items[0].chars5 is None


def test_rescore_fills_pair_and_by_pair_and_leaves_chars_out_when_unknown():
    from navigator.eval.retrieval import EvalRun, rescore

    old = EvalRun.model_validate_json(
        '{"meta": {"split": "test", "lang": "en"}, "items": [{"id": "qa-0002", "lang": "en", '
        '"type": "multi_hop", "expected": ["aia/anx_III"], "hits": ["aia/anx_III"], '
        '"first_rank": 1, "recall": {"recall@1": 1.0}, "rr": 1.0, "timings_ms": {}}]}'
    )
    golden = [
        item(2, type_="multi_hop", expected=TWO, pair="xref"),
        item(3, lang="it"),
        item(4),
    ]
    new = rescore(old, golden, "v3")
    assert new.items[0].pair == "xref"
    assert new.by_pair["xref"]["recall@1"] == 0.5
    assert "chars@5" not in new.metrics
    assert new.meta["not_retrieved"] == ["qa-0004"]  # the Italian item is not this run's


def test_paired_change_counts_lost_and_gained_items_on_shared_ids():
    from navigator.eval.retrieval import paired_change

    items = [item(n, type_="multi_hop", expected=TWO, pair="xref") for n in (1, 2, 3)]
    a = run_retrieval_eval(
        items, FakeRetriever({"question 1": TWO, "question 2": TWO}), "hybrid", ks=(5,)
    )
    b = run_retrieval_eval(
        items, FakeRetriever({"question 1": TWO, "question 3": TWO}), "hybrid", ks=(5,)
    )
    change = paired_change(a, b, type="multi_hop", pair="xref")
    assert change["n"] == 3
    assert change["a"] == round(2 / 3, 4) and change["b"] == round(2 / 3, 4)
    assert change["change"] == 0.0
    assert change["lost"] == 1 and change["gained"] == 1
    lo, hi = change["ci"]
    assert lo <= 0.0 <= hi


def test_paired_change_on_mrr():
    from navigator.eval.retrieval import EvalRun, ItemResult, paired_change

    def run(rr2: float) -> EvalRun:
        return EvalRun(items=[
            ItemResult(id=f"q{n}", lang="en", type="factual", expected=["x"], hits=["x"],
                       first_rank=1, recall={"recall@5": 1.0}, rr=rr, timings_ms={})
            for n, rr in ((1, 1.0), (2, rr2))
        ])  # fmt: skip

    change = paired_change(run(0.5), run(1.0), key="mrr")
    assert change["n"] == 2
    assert change["change"] == 0.25
    assert change["gained"] == 1 and change["lost"] == 0


def test_rescore_file_rewrites_one_run_in_place(tmp_path):
    from navigator.eval.retrieval import EvalRun, rescore_file

    run = run_retrieval_eval([item(1)], FakeRetriever({"question 1": ["x"]}), "hybrid", ks=(1,))
    run.meta.update({"split": "test", "golden_sha256": "old"})
    path = tmp_path / "baseline.json"
    path.write_text(run.model_dump_json(indent=2) + "\n", encoding="utf-8")
    other = tmp_path / "other.json"
    other.write_text("untouched", encoding="utf-8")
    golden = [item(1, expected=["x"])]  # the new set: the stored hit now answers it

    new = rescore_file(path, golden, "new")

    saved = EvalRun.model_validate_json(path.read_text(encoding="utf-8"))
    assert saved == new
    assert saved.meta["golden_sha256"] == "new" and saved.meta["rescored_from_golden"] == "old"
    assert saved.metrics["recall@1"] == 1.0
    assert other.read_text(encoding="utf-8") == "untouched"


class TraceRetriever(FakeRetriever):
    """Also returns fixed stage lists (chunk ids) when asked for a trace."""

    def __init__(self, answers, stages):
        super().__init__(answers)
        self.stages = stages

    def search(self, query, lang, mode="hybrid_rerank", k=8, candidates=50, **options):
        result = super().search(query, lang, mode, k, candidates, **options)
        if options.get("trace"):
            result.stages = self.stages
        return result


def test_run_records_stages_when_asked():
    stages = {
        "dense": ["aia/art_9#en"],
        "lexical": ["aia/art_6/par_2#en"],
        "fused": ["aia/art_9#en", "aia/art_1#en", "aia/art_6/par_2#en"],
        "rerank": ["aia/art_6/par_2#en", "aia/art_9#en", "aia/art_1#en"],
    }
    retriever = TraceRetriever({"question 1": ["aia/art_6/par_2"]}, stages)
    run = run_retrieval_eval([item(1)], retriever, "hybrid_rerank", ks=(1,), stages=True)
    assert retriever.options == {"trace": True}
    assert run.meta["stages"] is True
    assert run.items[0].stages == {
        "dense": {"aia/art_6/par_2": None},
        "lexical": {"aia/art_6/par_2": 1},
        "fused": {"aia/art_6/par_2": 3},
        "rerank": {"aia/art_6/par_2": 1},
    }


def test_no_stages_unless_asked():
    retriever = TraceRetriever({"question 1": ["aia/art_6/par_2"]}, {"dense": []})
    run = run_retrieval_eval([item(1)], retriever, "hybrid", ks=(1,))
    assert "trace" not in retriever.options
    assert run.items[0].stages is None and run.meta["stages"] is False


def test_a_run_without_stages_still_loads():
    from pathlib import Path

    from navigator.eval.retrieval import EvalRun

    baseline = Path(__file__).parents[3] / "eval" / "baselines" / "retrieval_fast.json"
    old = EvalRun.model_validate_json(baseline.read_text(encoding="utf-8"))
    assert old.items and all(r.stages is None for r in old.items)


def test_paired_change_by_language():
    from navigator.eval.retrieval import EvalRun, paired_change

    def result(gid, lang, recall):
        return ItemResult(id=gid, lang=lang, type="factual", expected=["x"], hits=[],
                          first_rank=None, recall={"recall@5": recall}, rr=recall,
                          timings_ms={})  # fmt: skip

    a = EvalRun(items=[result("qa-0001", "it", 0.0), result("qa-0002", "en", 1.0)])
    b = EvalRun(items=[result("qa-0001", "it", 1.0), result("qa-0002", "en", 0.0)])
    assert paired_change(a, b, lang="it")["change"] == 1.0
    assert paired_change(a, b, lang="en")["change"] == -1.0
    assert paired_change(a, b)["n"] == 2


# Retrieval as the answer path searches; intervals over questions (gap analysis E1, E2)


def test_as_answered_searches_with_the_answer_options_and_passages():
    retriever = FakeRetriever({"question 1": ["aia/rct_1", "aia/art_6/par_2", "aia/art_9"]})
    seen = []

    def options_for(lang):
        seen.append(lang)
        return {"max_recitals": 1}

    run = run_retrieval_eval(
        [item(1, lang="it")], retriever, "hybrid_rerank", options_for=options_for, shown_k=2
    )
    assert seen == ["it"] and retriever.options == {"max_recitals": 1}
    assert retriever.calls[0][3] == 2  # searched for the passages shown, not for max(ks)
    assert run.meta["ks"] == [1, 2] and run.meta["shown_k"] == 2
    [result] = run.items
    assert result.recall["recall@shown"] == result.recall["recall@2"] == 1.0
    assert run.metrics["recall@shown"] == 1.0


def test_shown_k_above_eight_keeps_the_usual_cutoffs():
    run = run_retrieval_eval([item(1)], FakeRetriever({}), "hybrid_rerank", shown_k=12)
    assert run.meta["ks"] == [1, 3, 5, 8, 12]


def test_rescore_keeps_recall_at_shown():
    from navigator.eval.retrieval import rescore

    retriever = FakeRetriever({"question 1": ["aia/art_9", "aia/art_6/par_2"]})
    run = run_retrieval_eval([item(1)], retriever, "hybrid_rerank", shown_k=2)
    again = rescore(run, [item(1, expected=["aia/art_9"])], "new")
    assert again.items[0].recall["recall@shown"] == 1.0
    assert again.metrics["recall@shown"] == 1.0


def test_question_groups_put_a_translation_with_its_source():
    from navigator.eval.retrieval import question_groups

    source = item(1)
    translation = source.model_copy(
        update={"id": "tr-qa-0001", "lang": "it", "origin": "translated",
                "translation_of": "qa-0001"}
    )  # fmt: skip
    assert question_groups([source, translation]) == {"qa-0001": "qa-0001", "tr-qa-0001": "qa-0001"}


def test_paired_change_over_questions_reports_the_groups():
    from navigator.eval.retrieval import EvalRun, paired_change

    def run(values):
        return EvalRun(items=[
            ItemResult(id=i, lang="en", type="factual", expected=["x"], hits=[], first_rank=None,
                       recall={"recall@5": v}, rr=v, timings_ms={})
            for i, v in values.items()
        ])  # fmt: skip

    a = run({"qa-1": 0.0, "tr-qa-1": 0.0, "qa-2": 1.0})
    b = run({"qa-1": 1.0, "tr-qa-1": 1.0, "qa-2": 1.0})
    groups = {"qa-1": "qa-1", "tr-qa-1": "qa-1", "qa-2": "qa-2"}
    change = paired_change(a, b, groups=groups)
    assert change["n"] == 3 and change["n_groups"] == 2 and change["gained"] == 2
    assert "n_groups" not in paired_change(a, b)
    unknown = paired_change(a, b, groups={"qa-1": "qa-1"})  # unknown ids are their own group
    assert unknown["n_groups"] == 3
