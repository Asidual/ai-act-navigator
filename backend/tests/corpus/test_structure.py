from pathlib import Path

import pytest

from navigator.corpus.structure import article_groups

RAW = Path(__file__).resolve().parents[3] / "corpus" / "raw"

DOC = b"""<html><body>
<div id="cpt_I"><p>CHAPTER I</p>
  <div id="art_1"><p>Article 1</p></div>
  <div id="art_2"><p>Article 2</p></div>
</div>
<div id="cpt_III">
  <div id="cpt_III.sct_2"><div id="art_9"><div id="009.001"><p>1.</p></div></div></div>
</div>
<div id="art_113"><p>outside</p></div>
</body></html>"""


def test_each_article_gets_its_innermost_chapter_or_section():
    assert article_groups(DOC) == {
        "aia/art_1": "cpt_I",
        "aia/art_2": "cpt_I",
        "aia/art_9": "cpt_III.sct_2",
    }


@pytest.mark.corpus
def test_the_consolidated_text_has_chapters_and_sections():
    groups = article_groups((RAW / "aia-consolidated.en.xhtml").read_bytes())
    assert groups["aia/art_9"] == "cpt_III.sct_2"
    assert groups["aia/art_5"] == "cpt_II"
    assert len(groups) >= 100
