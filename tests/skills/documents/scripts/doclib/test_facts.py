from pathlib import Path

import pytest

from doclib.facts import FactError, Facts, load, num, stale_document_facts


def test_num_formats_digits_and_sign() -> None:
    assert num(0.7512) == "0.751"
    assert num(0.0712, 3, sign=True) == "+0.071"
    assert num(-0.15, 2, sign=True) == "-0.15"


def test_put_rejects_a_duplicate_key(tmp_path: Path) -> None:
    facts = Facts(tmp_path / "facts.json")
    facts.put("a", "1", "x")
    with pytest.raises(FactError, match="duplicate"):
        facts.put("a", "2", "x")


def test_doc_requires_the_text_in_the_source(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    Path("adr.md").write_text("The lookahead gives **320ms** at 5.00% WER.\n")
    facts = Facts(tmp_path / "facts.json")
    assert facts.doc("lat", "320 ms", "adr.md", found="**320ms**") == "320 ms"
    with pytest.raises(FactError, match="not found"):
        facts.doc("wer", "6.00%", "adr.md")


def test_save_and_load_round_trip(tmp_path: Path) -> None:
    facts = Facts(tmp_path / "build" / "facts.json")
    facts.put("a", "0.750", "results.json")
    facts.save()
    assert load(tmp_path / "build" / "facts.json") == {
        "a": {"text": "0.750", "source": "results.json"}
    }
    assert load(tmp_path / "missing.json") == {}


def test_for_script_uses_the_build_directory(tmp_path: Path) -> None:
    assert (
        Facts.for_script(str(tmp_path / "build" / "facts.py")).path
        == tmp_path / "build" / "facts.json"
    )


def test_stale_document_facts_finds_edited_and_missing_sources(tmp_path: Path) -> None:
    (tmp_path / "adr.md").write_text("now 330ms\n")
    items = {
        "lat": {"text": "320 ms", "source": "adr.md", "found": "320ms"},
        "gone": {"text": "1", "source": "nope.md", "found": "1"},
        "computed": {"text": "0.75", "source": "results.json"},
    }
    errors = stale_document_facts(items, tmp_path)
    assert len(errors) == 2
    assert any("no longer occurs" in e for e in errors)
    assert any("missing" in e for e in errors)
