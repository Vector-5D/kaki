import json
import os

_DIR = os.path.dirname(__file__)
_SENTENCES_PATH = os.path.join(_DIR, "sentences.json")
_KANJI_GRADE_PATH = os.path.join(_DIR, "kanji_by_grade.json")

with open(_SENTENCES_PATH, encoding="utf-8") as f:
    SENTENCES: list[tuple[str, str]] = [(jp, en) for jp, en in json.load(f)]

with open(_KANJI_GRADE_PATH, encoding="utf-8") as f:
    KANJI_BY_GRADE: dict[str, list[str]] = json.load(f)


def get_kanji_in_sentence(sentence: str) -> set[str]:
    """Return the set of kanji characters in a sentence."""
    return {c for c in sentence if '\u4e00' <= c <= '\u9fff'}


def filter_sentences(known_kanji: set[str], sentences: list[tuple[str, str]] | None = None) -> list[tuple[str, str]]:
    """Return sentences whose kanji are all within known_kanji."""
    if sentences is None:
        sentences = SENTENCES
    return [
        (jp, en) for jp, en in sentences
        if get_kanji_in_sentence(jp).issubset(known_kanji)
    ]


def get_grade_kanji(grades: list[str]) -> set[str]:
    """Get combined kanji set for given school grades (e.g. ['1', '2', '3'])."""
    result: set[str] = set()
    for grade in grades:
        result.update(KANJI_BY_GRADE.get(str(grade), []))
    return result
