import json
import shutil
import subprocess
from pathlib import Path

import pytest

from code_agents import cli

REAL_SYNC = Path(__file__).resolve().parents[2] / "scripts/sync.py"


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(cwd), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def write_shared(root: Path, with_sync: bool) -> None:
    (root / "rules").mkdir(parents=True, exist_ok=True)
    (root / "rules/shared.md").write_text("# Shared\n\nShared rule.\n")
    (root / "skills").mkdir(exist_ok=True)
    (root / "skills/.keep").write_text("")
    (root / "mcp.json").write_text(json.dumps({"mcpServers": {}}))
    if with_sync:
        (root / "scripts").mkdir(exist_ok=True)
        shutil.copy(REAL_SYNC, root / "scripts/sync.py")


@pytest.fixture(autouse=True)
def allow_local_submodules(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "protocol.file.allow")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "always")


@pytest.fixture
def remote(tmp_path: Path) -> Path:
    path = tmp_path / "remote"
    path.mkdir()
    git(path, "init", "-q", "-b", "dev")
    write_shared(path, with_sync=True)
    git(path, "add", "-A")
    git(path, "commit", "-q", "-m", "first")
    return path


@pytest.fixture
def project(tmp_path: Path) -> Path:
    path = tmp_path / "proj"
    path.mkdir()
    git(path, "init", "-q", "-b", "main")
    return path


def initialised(project: Path, remote: Path) -> None:
    assert cli.main(["init", str(project), "--repo", str(remote), "--yes"]) == 0


def test_project_root_uses_the_git_root_of_a_subfolder(project):
    sub = project / "a/b"
    sub.mkdir(parents=True)

    assert cli.project_root(sub) == project.resolve()


def test_project_root_rejects_a_folder_outside_git(tmp_path):
    with pytest.raises(cli.CliError, match="not in a Git repository"):
        cli.project_root(tmp_path)


def test_project_root_rejects_a_missing_folder(tmp_path):
    with pytest.raises(cli.CliError, match="is not a folder"):
        cli.project_root(tmp_path / "missing")


def test_project_root_from_inside_the_submodule(project, remote):
    initialised(project, remote)

    assert cli.project_root(project / ".claude-shared") == project.resolve()


def test_init_adds_the_submodule_and_syncs(project, remote, capsys):
    initialised(project, remote)

    assert (project / ".claude-shared/scripts/sync.py").is_file()
    assert (project / "CLAUDE.md").is_file()
    assert (project / "AGENTS.md").is_file()
    assert (project / ".agents/skills").is_symlink()
    assert "code-agents-check" in capsys.readouterr().out


def test_init_without_yes_and_without_terminal_changes_nothing(project, remote, capsys):
    code = cli.main(["init", str(project), "--repo", str(remote)])

    assert code == cli.EXIT_DECLINED
    assert not (project / ".claude-shared").exists()
    assert "Use --yes" in capsys.readouterr().err


def test_check_then_sync_then_check(project, remote):
    initialised(project, remote)
    (project / "AGENTS.project.md").write_text("Project rule.\n")

    assert cli.main(["check", str(project)]) == cli.EXIT_PENDING
    assert cli.main(["sync", str(project), "--yes"]) == 0
    assert cli.main(["check", str(project)]) == 0


def test_sync_works_from_a_subfolder(project, remote, monkeypatch):
    initialised(project, remote)
    (project / "AGENTS.project.md").write_text("Project rule.\n")
    sub = project / "src"
    sub.mkdir()
    monkeypatch.chdir(sub)

    assert cli.main(["sync", "--yes"]) == 0
    assert "Project rule." in (project / "AGENTS.md").read_text()


def test_sync_without_checkout_points_to_init(project, capsys):
    assert cli.main(["sync", str(project)]) == cli.EXIT_ERROR
    assert "code-agents init" in capsys.readouterr().err


def test_old_pinned_submodule_gets_a_clear_message(project, tmp_path, capsys):
    old = tmp_path / "old"
    old.mkdir()
    git(old, "init", "-q", "-b", "dev")
    write_shared(old, with_sync=False)
    git(old, "add", "-A")
    git(old, "commit", "-q", "-m", "old")
    git(project, "submodule", "add", "-q", str(old), ".claude-shared")

    assert cli.main(["sync", str(project)]) == cli.EXIT_ERROR
    err = capsys.readouterr().err
    assert "too old" in err
    assert "push the sync script" in err


def test_update_moves_to_the_newest_commit_and_syncs(project, remote, capsys):
    initialised(project, remote)
    (remote / "rules/shared.md").write_text("# Shared\n\nNew rule.\n")
    git(remote, "commit", "-q", "-am", "change rule")

    assert cli.main(["update", str(project), "--yes"]) == 0

    assert "New rule." in (project / "AGENTS.md").read_text()
    assert "change rule" in capsys.readouterr().out


def test_update_with_nothing_new_says_so(project, remote, capsys):
    initialised(project, remote)

    assert cli.main(["update", str(project), "--yes"]) == 0
    assert "already the newest" in capsys.readouterr().out


def test_update_restores_the_old_commit_when_the_new_one_has_no_sync(project, remote, capsys):
    initialised(project, remote)
    old = git(project / ".claude-shared", "rev-parse", "HEAD")
    git(remote, "rm", "-q", "scripts/sync.py")
    git(remote, "commit", "-q", "-m", "remove sync")

    assert cli.main(["update", str(project), "--yes"]) == cli.EXIT_ERROR

    assert git(project / ".claude-shared", "rev-parse", "HEAD") == old
    captured = capsys.readouterr()
    assert "has no scripts/sync.py" in captured.err
    assert "Restored" in captured.out


def test_update_restores_the_old_commit_when_the_sync_fails(project, remote, capsys):
    initialised(project, remote)
    old = git(project / ".claude-shared", "rev-parse", "HEAD")
    (project / "CLAUDE.md").write_text("my own rules\n")
    (remote / "rules/shared.md").write_text("# Shared\n\nNew rule.\n")
    git(remote, "commit", "-q", "-am", "change rule")

    assert cli.main(["update", str(project), "--yes"]) == cli.EXIT_ERROR

    assert git(project / ".claude-shared", "rev-parse", "HEAD") == old


def test_update_refuses_local_edits_in_the_submodule(project, remote, capsys):
    initialised(project, remote)
    (project / ".claude-shared/rules/shared.md").write_text("edited\n")

    assert cli.main(["update", str(project), "--yes"]) == cli.EXIT_ERROR
    assert "local edits" in capsys.readouterr().err


def test_status_reports_pinned_commit_and_how_far_behind(project, remote, capsys):
    initialised(project, remote)
    capsys.readouterr()

    assert cli.main(["status", str(project)]) == 0
    assert "behind 0" in capsys.readouterr().out

    git(remote, "commit", "-q", "--allow-empty", "-m", "next")
    assert cli.main(["status", str(project)]) == cli.EXIT_PENDING
    assert "behind 1" in capsys.readouterr().out


def test_status_covers_several_projects(project, remote, tmp_path, capsys):
    initialised(project, remote)
    other = tmp_path / "other"
    other.mkdir()
    git(other, "init", "-q", "-b", "main")
    capsys.readouterr()

    cli.main(["status", str(project), str(other)])

    out = capsys.readouterr().out
    assert "pinned" in out
    assert "no .claude-shared checkout" in out


def test_doctor_marks_missing_tools(monkeypatch, capsys):
    monkeypatch.setattr(cli.shutil, "which", lambda name: None if name == "git" else "/bin/" + name)
    monkeypatch.setattr(cli.Path, "home", lambda: Path("/nonexistent"))

    assert cli.main(["doctor"]) == cli.EXIT_PENDING

    out = capsys.readouterr().out
    assert "MISSING  git" in out
    assert "ok       uv" in out


def test_doctor_passes_when_only_optional_tools_are_missing(monkeypatch, capsys):
    optional = {tool.command for tool in cli.TOOLS if not tool.required}
    monkeypatch.setattr(cli.shutil, "which", lambda name: None if name in optional else "/bin/" + name)
    monkeypatch.setattr(cli.Path, "home", lambda: Path("/nonexistent"))

    assert cli.main(["doctor"]) == 0
    assert "missing  tectonic" in capsys.readouterr().out
