"""The deterministic part of the writing-style skill: banned words, filler phrases, and dashes.

The rules come from skills/writing-style/references/banned-words.md, so the check and the
skill cannot drift. A tier-1 entry with a context condition in parentheses ("as a verb",
"when used as a transition", "outside of ...") is only a warning: a script cannot judge the
context, so a person reviews it. Tier 2 is not checked.
"""

import re
from dataclasses import dataclass
from pathlib import Path

QUOTED = re.compile(r'"([^"]+)"')
CONDITION = re.compile(r"\((as |when |outside |in |fine )", re.IGNORECASE)
EM_DASH = re.compile("—")
EN_DASH = re.compile("–")
RANGE_DASH = re.compile(r"[A-Za-z0-9]–[A-Za-z0-9]")


@dataclass(frozen=True)
class Rule:
    pattern: re.Pattern[str]
    label: str
    error: bool


def _word_pattern(word: str) -> str:
    if " " in word or "-" in word:
        return re.escape(word)
    stem = word[:-1] if word.endswith("e") else word
    ending = "(e|es|ed|ing)" if word.endswith("e") else "(s|es|ed|ing|d)?"
    return re.escape(stem) + ending


def _phrase_pattern(phrase: str) -> str:
    phrase = phrase.rstrip(".").replace("—", " ")
    parts = re.split(r"\[[^\]]*\]|\.\.\.|\b[XYZ]\b", phrase)
    return r".{1,60}?".join(re.escape(p.strip()) for p in parts if p.strip())


def load_rules(path: Path) -> list[Rule]:
    rules: list[Rule] = []
    section = ""
    for line in path.read_text().splitlines():
        if line.startswith("## "):
            section = line[3:].lower()
            continue
        if not line.startswith("- "):
            continue
        if section.startswith("tier 1"):
            head, _, tail = line.partition(" (")
            conditional = bool(tail) and bool(CONDITION.match("(" + tail))
            for word in QUOTED.findall(head):
                rules.append(
                    Rule(
                        re.compile(rf"\b{_word_pattern(word)}\b", re.IGNORECASE),
                        word,
                        not conditional,
                    )
                )
        elif "always banned" in section:
            for phrase in QUOTED.findall(line):
                rules.append(Rule(re.compile(_phrase_pattern(phrase), re.IGNORECASE), phrase, True))
    return rules


def find(text: str, rules: list[Rule], allow: tuple[str, ...] = ()) -> list[tuple[bool, str]]:
    """Return (is_error, message) for each hit. A hit inside a longer hit is dropped."""
    text = text.replace("’", "'")
    spans: list[tuple[int, int, Rule]] = []
    for rule in rules:
        spans.extend((m.start(), m.end(), rule) for m in rule.pattern.finditer(text))
    spans.sort(key=lambda s: (s[0], -(s[1] - s[0])))
    hits: list[tuple[bool, str]] = []
    end = -1
    for start, stop, rule in spans:
        if stop <= end:
            continue
        end = stop
        hits.append((rule.error, f"banned {rule.label!r}: ...{_context(text, start)}..."))
    for match in EM_DASH.finditer(text):
        hits.append((True, f"em dash: ...{_context(text, match.start())}..."))
    for match in EN_DASH.finditer(text):
        window = text[max(0, match.start() - 1) : match.end() + 1]
        if "range-dash" in allow and RANGE_DASH.fullmatch(window):
            continue
        hits.append((True, f"en dash: ...{_context(text, match.start())}..."))
    return hits


def _context(text: str, at: int) -> str:
    return text[max(0, at - 30) : at + 30].replace("\n", " ")


def word_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-.%+,]*", text))
