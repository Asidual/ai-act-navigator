"""Parse the model's answer: abstention marker and `[n]` citations; check the citations."""

import re

from pydantic import BaseModel

NO_ANSWER = "NO_ANSWER"
_GROUP = re.compile(r"\[(\d+(?:\s*,\s*\d+)*)\]")


class ParsedAnswer(BaseModel):
    abstained: bool
    text: str
    cited: list[int]  # unique, in order of first appearance


def parse_answer(raw: str) -> ParsedAnswer:
    text = raw.strip()
    # The marker alone on the first line, tolerating "**NO_ANSWER**" or "NO_ANSWER."
    if re.sub(r"[^A-Z_]", "", text.split("\n", 1)[0]) == NO_ANSWER:
        return ParsedAnswer(abstained=True, text="", cited=[])
    cited: list[int] = []
    for group in _GROUP.findall(text):
        for n in (int(x) for x in group.split(",")):
            if n not in cited:
                cited.append(n)
    return ParsedAnswer(abstained=False, text=text, cited=cited)


def check_citations(parsed: ParsedAnswer, n_passages: int) -> list[str]:
    """Problems with the citations; empty when the answer can be shown."""
    if parsed.abstained:
        return []
    if not parsed.cited:
        return ["no citation"]
    return [f"unknown passage [{n}]" for n in parsed.cited if not 1 <= n <= n_passages]
