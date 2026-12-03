"""Human-readable citation labels built from provision ids.

`aia/art_27/par_1/pt_f` -> `Art. 27(1)(f)` (en) / `Art. 27, par. 1, lett. f)` (it).
"""

from navigator.corpus.model import Lang

ACTS = {"aiomni": {"en": "Digital Omnibus on AI", "it": "Omnibus digitale sull'IA"}}


def is_binding(provision_id: str) -> bool:
    """Recitals are the only non-binding provisions in the corpus."""
    return "/rct_" not in provision_id


def _value(segment: str) -> str:
    return segment.split("_", 1)[1]


LATIN = ["bis", "ter", "quater", "quinquies", "sexies"]


# Roman sub-points; "v" and "x" are read as letters, the commoner case at point level.
ROMAN = {"i", "ii", "iii", "iv", "vi", "vii", "viii", "ix"}


def _is_roman(value: str) -> bool:
    return value in ROMAN


def _is_letter(value: str) -> bool:
    return value.isalpha() and value.islower()


def _it_point(value: str, nested: bool) -> str:
    """Italian label of one point: `lett. f)`, `lett. b-bis)` for an inserted `(ba)`,
    `ii)` for a roman sub-point, `punto 39` for a number."""
    if not _is_letter(value):
        return f", punto {value}"
    if nested and _is_roman(value):
        return f", {value})"
    if len(value) == 2 and value[1] < "f" and not _is_roman(value):
        value = f"{value[0]}-{LATIN[ord(value[1]) - ord('a')]}"
    return f", lett. {value})"


def citation_label(provision_id: str, lang: Lang) -> str:
    act, *segments = provision_id.split("/")
    root, rest = segments[0], segments[1:]
    it = lang == "it"
    prefix = ACTS.get(act, {}).get(lang)
    kind = root.split("_", 1)[0]

    if kind == "rct":
        word = ("considerando" if prefix else "Considerando") if it else "Recital"
        label = f"{word} {_value(root)}"
    elif kind == "art":
        label = f"Art. {_value(root)}"
        if it:
            nested = False
            for seg in rest:
                v = _value(seg)
                if seg.startswith("par_"):
                    label += f", par. {v}"
                else:
                    label += _it_point(v, nested)
                    nested = True
        else:
            label += "".join(f"({_value(seg)})" for seg in rest)
    else:  # annex
        label = f"{'Allegato' if it else 'Annex'} {_value(root)}"
        first_point = True
        for seg in rest:
            v = _value(seg)
            if seg.startswith("sec_"):
                label += f", {'Sezione' if it else 'Section'} {v}"
            elif first_point:
                label += f", {'punto' if it else 'point'} {v}"
                first_point = False
            elif it:
                label += _it_point(v, nested=True)
            else:
                label += f"({v})"
    return f"{prefix}, {label}" if prefix else label
