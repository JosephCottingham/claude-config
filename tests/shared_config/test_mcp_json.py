import json
import re
import subprocess
from pathlib import Path

import pytest

MCP = json.loads((Path(__file__).resolve().parents[2] / "mcp.json").read_text())["mcpServers"]
PINNED = re.compile(r"(@v?\d[\w.\-]*$|==\d|@[0-9a-f]{40}$)")
RUNNERS = {"uvx", "npx"}


def shell_packages(args: list[str]) -> list[str]:
    """Return the packages that a shell command line runs with a package runner."""
    return [package for script in args for package in re.findall(r"\b(?:npx|uvx)\s+(?:-\S+\s+)*([^\s;]+)", script)]


@pytest.mark.parametrize("name", sorted(name for name, server in MCP.items() if server.get("command") == "sh"))
def test_every_shell_server_is_pinned(name: str) -> None:
    packages = shell_packages(MCP[name]["args"])
    assert packages, f"{name} runs a shell command that this test cannot check"
    assert all(PINNED.search(package) for package in packages), f"{name} runs {packages} without a version"


def package_argument(args: list[str]) -> str:
    """Return the argument that names the package: the one after --from, or the first non-flag."""
    if "--from" in args:
        return args[args.index("--from") + 1]
    return next(arg for arg in args if not arg.startswith("-"))


STDIO_KEYS = {"type", "command", "args", "env"}
HTTP_KEYS = {"type", "url"}
HTTP_AUTH_KEYS = {"headersHelper", "bearerTokenEnvVar"}


@pytest.mark.parametrize("name", sorted(MCP))
def test_every_server_that_downloads_code_is_pinned(name: str) -> None:
    server = MCP[name]
    if "command" not in server:
        pytest.skip("no local command to pin")
    if server["command"] not in RUNNERS:
        pytest.skip("not a package runner")
    package = package_argument(server["args"])
    assert PINNED.search(package), f"{name} runs {package} without a version or commit"


@pytest.mark.parametrize("name", sorted(MCP))
def test_every_server_has_valid_transport(name: str) -> None:
    server = MCP[name]
    transport = server.get("type", "stdio")
    if transport == "http":
        assert set(server) - HTTP_AUTH_KEYS == HTTP_KEYS, f"{name} has unexpected keys for http transport"
        assert server["url"].startswith("https://"), f"{name} http url must use https"
    else:
        assert transport == "stdio"
        assert set(server) <= STDIO_KEYS, f"{name} has unexpected keys for stdio transport"


@pytest.mark.parametrize(("key", "expected"), [("", {}), ("abc", {"Authorization": "Bearer abc"})])
def test_consensus_sends_a_header_only_with_a_key(key: str, expected: dict[str, str]) -> None:
    helper = MCP["consensus"]["headersHelper"]
    done = subprocess.run(
        ["sh", "-c", helper],
        env={"CONSENSUS_API_KEY": key, "HOME": "/nonexistent"},
        capture_output=True,
        text=True,
        check=True,
    )
    assert json.loads(done.stdout) == expected


def test_consensus_reads_the_key_file(tmp_path: Path) -> None:
    (tmp_path / ".config").mkdir()
    (tmp_path / ".config/agent-secrets.env").write_text("CONSENSUS_API_KEY=from-file\n")
    helper = MCP["consensus"]["headersHelper"]
    done = subprocess.run(["sh", "-c", helper], env={"HOME": str(tmp_path)}, capture_output=True, text=True, check=True)
    assert json.loads(done.stdout) == {"Authorization": "Bearer from-file"}
