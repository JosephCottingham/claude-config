import json
import re
from pathlib import Path

import pytest

MCP = json.loads((Path(__file__).resolve().parents[2] / "mcp.json").read_text())["mcpServers"]
PINNED = re.compile(r"(@v?\d[\w.\-]*$|==\d|@[0-9a-f]{40}$)")
RUNNERS = {"uvx", "npx"}


def package_argument(args: list[str]) -> str:
    """Return the argument that names the package: the one after --from, or the first non-flag."""
    if "--from" in args:
        return args[args.index("--from") + 1]
    return next(arg for arg in args if not arg.startswith("-"))


@pytest.mark.parametrize("name", sorted(MCP))
def test_every_server_that_downloads_code_is_pinned(name: str) -> None:
    server = MCP[name]
    if server["command"] not in RUNNERS:
        pytest.skip("not a package runner")
    package = package_argument(server["args"])
    assert PINNED.search(package), f"{name} runs {package} without a version or commit"


@pytest.mark.parametrize("name", sorted(MCP))
def test_every_server_is_stdio_with_known_keys(name: str) -> None:
    assert set(MCP[name]) <= {"type", "command", "args", "env"}
    assert MCP[name].get("type", "stdio") == "stdio"
