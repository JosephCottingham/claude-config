import stat
from pathlib import Path

import pytest

from code_agents import cli
from code_agents.keys import KEYS, EnvFile, KeyMenu

PERPLEXITY, CONSENSUS = KEYS
VALUE = "pplx-0123456789abcd"


class ScriptedPrompter:
    def __init__(self, *answers: str | None):
        self.answers = list(answers)

    def select(self, message: str, choices: list[tuple[str, str]]) -> str | None:
        return self.answers.pop(0)

    def secret(self, message: str) -> str | None:
        return self.answers.pop(0)


@pytest.fixture
def secrets(tmp_path: Path) -> EnvFile:
    return EnvFile(tmp_path / ".config/agent-secrets.env")


def menu(secrets: EnvFile, output: list[str], *answers: str | None) -> KeyMenu:
    return KeyMenu(secrets, ScriptedPrompter(*answers), output.append)


def test_set_writes_an_owner_only_file_and_never_shows_the_key(secrets):
    output: list[str] = []

    menu(secrets, output, PERPLEXITY.name, "set", VALUE, "exit").run()

    assert secrets.get(PERPLEXITY.name) == VALUE
    assert stat.S_IMODE(secrets.path.stat().st_mode) == 0o600
    assert VALUE not in "\n".join(output)


def test_remove_deletes_the_key(secrets):
    secrets.set(CONSENSUS.name, VALUE)

    menu(secrets, [], CONSENSUS.name, "remove", "exit").run()

    assert secrets.get(CONSENSUS.name) is None


def test_change_keeps_other_lines_and_removes_duplicates(secrets):
    secrets.path.parent.mkdir(parents=True)
    secrets.path.write_text("# mine\nexport OTHER=1\nCONSENSUS_API_KEY=old1\nexport CONSENSUS_API_KEY=old2\n")

    secrets.set(CONSENSUS.name, "new")

    assert secrets.path.read_text() == "# mine\nexport OTHER=1\nCONSENSUS_API_KEY=new\n"


@pytest.mark.parametrize("value", ["", None, "has space", "a;rm -rf /", "$(id)"])
def test_bad_values_change_nothing(secrets, value):
    menu(secrets, [], PERPLEXITY.name, "set", value, "exit").run()

    assert not secrets.path.exists()


def test_describe_shows_only_the_end_of_a_key(secrets):
    secrets.set(PERPLEXITY.name, VALUE)

    line = menu(secrets, []).describe(PERPLEXITY)

    assert "ends in abcd" in line
    assert VALUE not in line


def test_cli_without_a_terminal_lists_the_keys(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setattr(cli.sys.stdin, "isatty", lambda: False)

    assert cli.main(["keys"]) == 0

    out = capsys.readouterr().out
    assert "PERPLEXITY_API_KEY" in out
    assert "not set" in out
