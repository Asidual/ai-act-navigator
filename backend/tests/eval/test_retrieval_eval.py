from navigator.eval.retrieval import run_retrieval_eval, select_items
from navigator.golden.schema import GoldenItem
from navigator.retrieval.search import Hit, SearchResult


def item(n: int, lang="en", type_="factual", status="approved", expected=None, fast=False):
    return GoldenItem(
        id=f"qa-{n:04d}", lang=lang, question=f"question {n}", type=type_,
        expected_provisions=[] if type_ == "unanswerable" else (expected or ["aia/art_6/par_2"]),
        origin="hand", status=status, split="test", fast=fast,
    )  # fmt: skip


class FakeRetriever:
    """Returns fixed provision ids per question; records the calls."""

    def __init__(self, answers: dict[str, list[str]]):
        self.answers = answers
        self.calls = []

    def search(self, query, lang, mode="hybrid_rerank", k=8, candidates=50):
        self.calls.append((query, lang, mode, k, candidates))
        pids = self.answers.get(query, [])[:k]
        hits = [
            Hit(chunk_id=f"{p}#{lang}", provision_id=p, heading="", text="", score=1.0, rank=i)
            for i, p in enumerate(pids, start=1)
        ]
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
