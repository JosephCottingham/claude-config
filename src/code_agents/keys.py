"""Set and change the API keys that the shared MCP servers read."""

import os
import re
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import questionary

VALUE_RE = re.compile(r"^[A-Za-z0-9._:+/=-]+$")


@dataclass(frozen=True)
class ApiKey:
    name: str
    used_for: str
    codex_needs_copy: bool = False


KEYS = (
    ApiKey("PERPLEXITY_API_KEY", "Perplexity web search"),
    ApiKey("CONSENSUS_API_KEY", "Consensus literature search", codex_needs_copy=True),
)


class Prompter(Protocol):
    def select(self, message: str, choices: list[tuple[str, str]]) -> str | None: ...

    def secret(self, message: str) -> str | None: ...


class TerminalPrompter:
    def select(self, message: str, choices: list[tuple[str, str]]) -> str | None:
        options = [questionary.Choice(title, value=value) for title, value in choices]
        return questionary.select(message, choices=options).ask()

    def secret(self, message: str) -> str | None:
        return questionary.password(message).ask()


class EnvFile:
    """A NAME=value file that only its owner can read. Other lines stay as they are."""

    def __init__(self, path: Path):
        self.path = path

    def _lines(self) -> list[str]:
        return self.path.read_text().splitlines() if self.path.is_file() else []

    @staticmethod
    def _assigns(line: str, name: str) -> bool:
        return line.strip().removeprefix("export ").startswith(f"{name}=")

    def get(self, name: str) -> str | None:
        values = [line.split("=", 1)[1].strip().strip("\"'") for line in self._lines() if self._assigns(line, name)]
        return values[-1] if values and values[-1] else None

    def set(self, name: str, value: str | None) -> None:
        lines = [line for line in self._lines() if not self._assigns(line, name)]
        if value is not None:
            lines.append(f"{name}={value}")
        elif not self.path.is_file():
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_name(f"{self.path.name}.tmp")
        temporary.unlink(missing_ok=True)
        descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "w") as handle:
            handle.write("".join(f"{line}\n" for line in lines))
        temporary.replace(self.path)


class KeyMenu:
    def __init__(self, secrets: EnvFile, codex: EnvFile, prompter: Prompter, echo: Callable[[str], None] = print):
        self.secrets = secrets
        self.codex = codex
        self.prompter = prompter
        self.echo = echo

    def describe(self, key: ApiKey) -> str:
        value = self.secrets.get(key.name)
        state = "not set" if value is None else f"set, ends in {value[-4:]}" if len(value) >= 12 else "set"
        if value is not None and key.codex_needs_copy and self.codex.get(key.name) != value:
            state += ", not in Codex"
        return f"{key.name:<20} {state:<28} {key.used_for}"

    def show(self) -> None:
        for key in KEYS:
            self.echo(self.describe(key))

    def save(self, key: ApiKey, value: str | None) -> None:
        self.secrets.set(key.name, value)
        written = [self.secrets.path]
        if key.codex_needs_copy:
            self.codex.set(key.name, value)
            written.append(self.codex.path)
        action = "Removed" if value is None else "Saved"
        self.echo(f"{action} {key.name}: {', '.join(str(path) for path in written)}")
        self.echo("Start a new agent session to use the change.")

    def edit(self, key: ApiKey) -> None:
        actions = [("Set a new value", "set")]
        if self.secrets.get(key.name) is not None:
            if key.codex_needs_copy:
                actions.append(("Copy the value to Codex", "copy"))
            actions.append(("Remove", "remove"))
        action = self.prompter.select(key.name, [*actions, ("Back", "back")])
        if action == "set":
            value = (self.prompter.secret(f"Paste {key.name} (hidden)") or "").strip()
            if not value:
                self.echo("Nothing changed.")
            elif not VALUE_RE.match(value):
                self.echo("That value has spaces or other characters that a key does not have. Nothing changed.")
            else:
                self.save(key, value)
        elif action == "copy":
            self.save(key, self.secrets.get(key.name))
        elif action == "remove":
            self.save(key, None)

    def run(self) -> None:
        while True:
            choices = [(self.describe(key), key.name) for key in KEYS]
            selected = self.prompter.select("API keys", [*choices, ("Exit", "exit")])
            key = next((key for key in KEYS if key.name == selected), None)
            if key is None:
                return
            self.edit(key)


def default_menu() -> KeyMenu:
    home = Path.home()
    return KeyMenu(EnvFile(home / ".config/agent-secrets.env"), EnvFile(home / ".codex/.env"), TerminalPrompter())
