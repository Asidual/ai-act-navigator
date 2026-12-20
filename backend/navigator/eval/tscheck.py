"""Why the Italian lexical search misses a provision that the English one finds.

For each translated `dev` pair (golden v4) where the expected provision is among the English
lexical candidates and not among the Italian ones, the question and the provision's chunks
go through Postgres text search as the search does (`plainto_tsquery` with the language's
configuration, terms OR-ed, ranked by `ts_rank` with normalisation 1): the question's
tokens and their lexemes, the query lexemes the chunks lack, and the chunks' full rank
without the candidate window. Design:
`docs/superpowers/specs/2026-12-20-italian-diagnosis-design.md` (section 4); the causes
are classified by hand in `eval/results/notes.md`.
"""

from typing import Any

from navigator.eval.langpairs import lang_pairs
from navigator.eval.retrieval import EvalRun
from navigator.golden.schema import GoldenItem
from navigator.index.db import TS_CONFIG

# the query of the lexical search (retrieval/search.py): plainto_tsquery, terms OR-ed
QUERY = "replace(plainto_tsquery(%s::regconfig, %s)::text, '&', '|')::tsquery"


def _ids(conn, sql: str, *args) -> list[str]:
    return [r[0] for r in conn.execute(sql, args).fetchall()]


def provision_chunks(conn, pid: str, lang: str) -> list[str]:
    """The chunks in `lang` that cover the provision by the recall rule (`metrics.covers`):
    its own chunk and `~n` parts; else its descendants' chunks; else the nearest ancestor's
    chunk if that chunk is whole (not split, no descendant chunks). In id order."""
    own = _ids(
        conn, "SELECT id FROM chunks WHERE id = %s OR id LIKE %s ORDER BY id",
        f"{pid}#{lang}", f"{pid}#{lang}~%",
    )  # fmt: skip
    if own:
        return own
    below = _ids(
        conn, "SELECT id FROM chunks WHERE lang = %s AND provision_id LIKE %s ORDER BY id",
        lang, f"{pid}/%",
    )  # fmt: skip
    if below:
        return below
    parts = pid.split("/")
    for i in range(len(parts) - 1, 0, -1):
        ancestor = "/".join(parts[:i])
        ids = _ids(
            conn, "SELECT id FROM chunks WHERE id = %s OR id LIKE %s ORDER BY id",
            f"{ancestor}#{lang}", f"{ancestor}#{lang}~%",
        )  # fmt: skip
        if ids:
            whole = len(ids) == 1 and not _ids(
                conn, "SELECT id FROM chunks WHERE lang = %s AND provision_id LIKE %s LIMIT 1",
                lang, f"{ancestor}/%",
            )  # fmt: skip
            return ids if whole else []
    return []


def lexeme_report(conn, question: str, chunk_ids: list[str], config: str) -> dict[str, Any]:
    """The question's tokens with their lexemes (blanks dropped), its query lexemes in
    order, and those absent from every one of the chunks."""
    tokens = [
        {"token": token, "alias": alias, "lexemes": lexemes}
        for token, alias, lexemes in conn.execute(
            "SELECT token, alias, lexemes FROM ts_debug(%s::regconfig, %s) WHERE alias <> 'blank'",
            (config, question),
        ).fetchall()
    ]
    query: list[str] = []
    for t in tokens:
        for lexeme in t["lexemes"] or []:
            if lexeme not in query:
                query.append(lexeme)
    present = {
        r[0]
        for r in conn.execute(
            "SELECT DISTINCT unnest(tsvector_to_array(tsv)) FROM chunks WHERE id = ANY(%s)",
            (chunk_ids,),
        ).fetchall()
    }
    return {
        "tokens": tokens,
        "query_lexemes": query,
        "missing": [lexeme for lexeme in query if lexeme not in present],
    }


# Italian question and modal words the `italian` configuration keeps as terms (cosa, quale,
# quando, deve/devono, dobbiamo, possono, fare, essere, avere, altro/altri); their English
# counterparts are stop words or rare in the law ("must" against "shall"). A diagnostic
# only: the search does not drop them.
QUESTION_WORDS_IT = frozenset(
    {"cos", "qual", "quand", "dev", "dobb", "poss", "far", "esser", "aver", "altri", "altro"}
)


def lexical_rank(
    conn, question: str, chunk_ids: list[str], lang: str, drop: set[str] | frozenset = frozenset()
) -> int | None:
    """Best rank of the chunks in the full lexical ranking (no candidate window); None when
    none of them shares a query term. `drop`: query lexemes left out (a diagnostic)."""
    if drop:
        kept = [x for x in lexeme_report(conn, question, [], TS_CONFIG[lang])["query_lexemes"]
                if x not in drop]  # fmt: skip
        if not kept:
            return None
        query = "%s::tsquery"
        args: tuple = (" | ".join("'" + x.replace("'", "''") + "'" for x in kept),)
    else:
        query, args = QUERY, (TS_CONFIG[lang], question)
    row = conn.execute(
        f"""
        WITH q AS (SELECT {query} AS query),
        ranked AS (
            SELECT c.id, row_number() OVER (ORDER BY ts_rank(c.tsv, q.query, 1) DESC, c.id) AS n
            FROM chunks c, q
            WHERE c.lang = %s AND q.query <> ''::tsquery AND c.tsv @@ q.query
        )
        SELECT min(n) FROM ranked WHERE id = ANY(%s)
        """,
        (*args, lang, chunk_ids),
    ).fetchone()
    return None if row[0] is None else int(row[0])


def ts_check(conn, run: EvalRun, golden: list[GoldenItem]) -> list[dict[str, Any]]:
    """Every expected provision of a pair that English lexical search finds among its
    candidates and Italian does not, with both sides' lexeme reports and full ranks."""
    results = {r.id: r for r in run.items}
    questions = {g.id: g.question for g in golden}
    out = []
    for p in lang_pairs(golden):
        if p.source not in results or p.translation not in results:
            continue
        a, b = results[p.source], results[p.translation]
        en, it = (a, b) if a.lang == "en" else (b, a)
        if en.stages is None or it.stages is None:
            raise ValueError("run has no stage trace; rerun eval retrieval with --stages")
        for pid in it.expected:
            en_rank = en.stages.get("lexical", {}).get(pid)
            if en_rank is None or it.stages.get("lexical", {}).get(pid) is not None:
                continue
            case: dict[str, Any] = {"en_id": en.id, "it_id": it.id, "provision": pid}
            for side in (en, it):
                ids = provision_chunks(conn, pid, side.lang)
                q = questions.get(side.id, "")
                case[side.lang] = {
                    "question": q,
                    "chunks": ids,
                    "candidate_rank": side.stages["lexical"].get(pid),
                    "full_rank": lexical_rank(conn, q, ids, side.lang),
                    **lexeme_report(conn, q, ids, TS_CONFIG[side.lang]),
                }
            report = case["it"]
            report["question_words"] = [
                x for x in report["query_lexemes"] if x in QUESTION_WORDS_IT
            ]
            report["full_rank_without_question_words"] = lexical_rank(
                conn, report["question"], report["chunks"], "it", drop=QUESTION_WORDS_IT
            )
            out.append(case)
    return out
