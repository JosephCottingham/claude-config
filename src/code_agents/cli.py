"""The code-agents command. The sync logic lives in the sync.py that each project pins."""

import argparse
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from code_agents.keys import default_menu

REPO_URL = "https://github.com/JosephCottingham/claude-config.git"
SUBMODULE = ".claude-shared"
EXIT_PENDING = 1
EXIT_ERROR = 2
EXIT_DECLINED = 3

PRE_COMMIT_HOOK = f"""  - repo: local
    hooks:
      - id: code-agents-check
        name: code-agents check
        entry: uv run {SUBMODULE}/scripts/sync.py --check
        language: system
        always_run: true
        pass_filenames: false"""


@dataclass(frozen=True)
class Tool:
    command: str
    needed_for: str
    install: str
    required: bool = False


TOOLS = (
    Tool("git", "the shared config submodule", "install git with your package manager", required=True),
    Tool("uv", "code-agents and the sync script", "see https://docs.astral.sh/uv/", required=True),
    Tool("uvx", "most MCP servers", "it comes with uv", required=True),
    Tool("npx", "the shadcn, chrome-devtools, mobilebuildmcp and mobile-mcp MCP servers", "install Node.js"),
    Tool("tectonic", "LaTeX and PDF builds of the documents skill", "run scripts/ec2-bootstrap.sh"),
    Tool(
        "soffice", "DOCX and PPTX checks of the documents skill", "install libreoffice-impress and libreoffice-writer"
    ),
    Tool("pdftoppm", "page images of the documents skill", "install poppler-utils"),
)


class CliError(Exception):
    pass


def git(cwd: Path, *args: str) -> str:
    result = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)
    if result.returncode:
        raise CliError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def project_root(path: Path) -> Path:
    if not path.is_dir():
        raise CliError(f"{path} is not a folder.")
    try:
        root = Path(git(path, "rev-parse", "--show-toplevel"))
    except CliError as error:
        raise CliError(f"{path.resolve()} is not in a Git repository.") from error
    # From inside the submodule, the project is the repository that contains it.
    superproject = git(root, "rev-parse", "--show-superproject-working-tree")
    return Path(superproject) if superproject and root.name == SUBMODULE else root


def sync_script(root: Path) -> Path:
    script = root / SUBMODULE / "scripts/sync.py"
    if script.is_file():
        return script
    if (root / "rules/shared.md").is_file() and (root / "scripts/sync.py").is_file():
        return root / "scripts/sync.py"
    if (root / SUBMODULE).is_dir() and any((root / SUBMODULE).iterdir()):
        raise CliError(
            f"The pinned {SUBMODULE} is too old: it has no scripts/sync.py. "
            "Run: code-agents update. If that finds nothing newer, push the sync script to the shared repository first."
        )
    raise CliError(f"{root} has no {SUBMODULE} checkout. Run: code-agents init")


def run_sync(root: Path, args: argparse.Namespace, check: bool = False) -> int:
    command = ["uv", "run", "--script", str(sync_script(root)), str(root)]
    flags = {"--check": check, "--diff": args.diff, "--yes": getattr(args, "yes", False)}
    command += [flag for flag, enabled in flags.items() if enabled]
    sys.stdout.flush()
    return subprocess.run(command).returncode


def confirm(question: str, yes: bool) -> bool:
    if yes:
        return True
    if not sys.stdin.isatty():
        print("No terminal to confirm. Use --yes to apply the changes.", file=sys.stderr)
        return False
    return input(f"{question} [y/N] ").strip().lower() in ("y", "yes")


def init(root: Path, args: argparse.Namespace) -> int:
    shared = root / SUBMODULE
    if not (shared / "scripts/sync.py").is_file():
        registered = shared.exists() and (shared / ".git").exists()
        listed = (root / ".gitmodules").is_file() and SUBMODULE in (root / ".gitmodules").read_text()
        if registered:
            sync_script(root)
        question = (
            f"Check out the {SUBMODULE} submodule in {root}?"
            if listed
            else f"Add the submodule {args.repo} at {SUBMODULE} in {root}?"
        )
        if not confirm(question, args.yes):
            print("No changes made.")
            return EXIT_DECLINED
        if listed:
            git(root, "submodule", "update", "--init", SUBMODULE)
        else:
            git(root, "submodule", "add", args.repo, SUBMODULE)

    code = run_sync(root, args)
    if code == 0:
        print("\nNext: review `git status`, then commit.")
        print("To stop old files, add this hook to .pre-commit-config.yaml:\n")
        print(PRE_COMMIT_HOOK)
    elif code == EXIT_DECLINED:
        print(f"The {SUBMODULE} submodule stays. Run `code-agents sync` when you are ready.")
    return code


def update(root: Path, args: argparse.Namespace) -> int:
    shared = root / SUBMODULE
    if not (shared / ".git").exists():
        raise CliError(f"{root} has no {SUBMODULE} checkout. Run: code-agents init")
    if git(shared, "status", "--porcelain", "--untracked-files=no"):
        raise CliError(f"{SUBMODULE} has local edits. Commit or discard them first.")

    key = f"submodule.{SUBMODULE}.branch"
    branch = "HEAD"
    if (root / ".gitmodules").is_file():
        result = subprocess.run(
            ["git", "-C", str(root), "config", "-f", ".gitmodules", key], capture_output=True, text=True
        )
        branch = result.stdout.strip() or branch
    old = git(shared, "rev-parse", "HEAD")
    git(shared, "fetch", "--quiet", "origin", branch)
    new = git(shared, "rev-parse", "FETCH_HEAD")
    if old == new:
        print("The shared config is already the newest.")
        return run_sync(root, args)

    print(f"New shared commits ({old[:7]} -> {new[:7]}):")
    print(git(shared, "log", "--oneline", f"{old}..{new}") or "  (the remote moved back)")
    if not confirm(f"Move {SUBMODULE} to {new[:7]}?", args.yes):
        print("No changes made.")
        return EXIT_DECLINED

    # Remember a symbolic branch so that a restore does not leave a detached HEAD.
    previous = subprocess.run(
        ["git", "-C", str(shared), "symbolic-ref", "--quiet", "--short", "HEAD"], capture_output=True, text=True
    ).stdout.strip()
    git(shared, "checkout", "--quiet", "--detach", new)
    code = EXIT_ERROR
    try:
        if not (shared / "scripts/sync.py").is_file():
            raise CliError(
                f"The newest {SUBMODULE} has no scripts/sync.py. Push the sync script to the shared repository first."
            )
        code = run_sync(root, args)
    finally:
        if code != 0:
            git(shared, "checkout", "--quiet", previous or old)
            print(f"Restored {SUBMODULE} to {old[:7]}.")
    return code


def doctor() -> int:
    missing_required = False
    for tool in TOOLS:
        found = shutil.which(tool.command) or (Path.home() / ".local/bin" / tool.command).exists()
        if found:
            print(f"  ok       {tool.command}")
            continue
        level = "MISSING" if tool.required else "missing"
        missing_required |= tool.required
        print(f"  {level:<8} {tool.command}: needed for {tool.needed_for}. To fix: {tool.install}.")
    return EXIT_PENDING if missing_required else 0


def status(paths: list[Path]) -> int:
    behind_any = False
    for path in paths:
        root = project_root(path)
        shared = root / SUBMODULE
        if not (shared / ".git").exists():
            print(f"{root}: no {SUBMODULE} checkout")
            continue
        pinned = git(shared, "rev-parse", "--short", "HEAD")
        fetched = subprocess.run(["git", "-C", str(shared), "fetch", "--quiet", "origin"], capture_output=True)
        behind = "unknown"
        if fetched.returncode == 0:
            counted = subprocess.run(
                ["git", "-C", str(shared), "rev-list", "--count", "HEAD..origin/HEAD"], capture_output=True, text=True
            )
            behind = counted.stdout.strip() if counted.returncode == 0 else behind
        try:
            check = subprocess.run(
                ["uv", "run", "--script", str(sync_script(root)), str(root), "--check"], capture_output=True, text=True
            ).returncode
            files = {0: "clean", EXIT_PENDING: "changes pending"}.get(check, "check failed")
        except CliError:
            files = "no sync.py"
        behind_any |= behind not in ("0",)
        print(f"{root}: pinned {pinned}, behind {behind}, generated files {files}")
    return EXIT_PENDING if behind_any else 0


def keys() -> int:
    menu = default_menu()
    if sys.stdin.isatty():
        menu.run()
    else:
        menu.show()
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="code-agents", description="Manage the shared agent config.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("keys", help="set or change API keys", description="set or change API keys")
    commands.add_parser("doctor", help="list missing tools", description="list missing tools")
    status_command = commands.add_parser(
        "status", help="show the pinned version of each project", description="show the pinned version of each project"
    )
    status_command.add_argument("paths", nargs="*", default=[Path(".")], type=Path, help="project folders")
    help_text = {
        "init": "add the submodule, then sync",
        "sync": "make links and write the generated files",
        "check": "show pending changes; exit 1 if any",
        "update": "move to the newest shared config, then sync",
    }
    for name, text in help_text.items():
        command = commands.add_parser(name, help=text, description=text)
        command.add_argument("path", nargs="?", default=".", type=Path, help="project folder")
        command.add_argument("--diff", action="store_true", help="show the full text changes")
        if name != "check":
            command.add_argument("--yes", action="store_true", help="apply without a question")
        if name == "init":
            command.add_argument("--repo", default=REPO_URL, help="shared config repository")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "keys":
            return keys()
        if args.command == "doctor":
            return doctor()
        if args.command == "status":
            return status(args.paths)
        root = project_root(args.path)
        match args.command:
            case "init":
                return init(root, args)
            case "sync":
                return run_sync(root, args)
            case "check":
                return run_sync(root, args, check=True)
            case _:
                return update(root, args)
    except CliError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return EXIT_ERROR
    except (KeyboardInterrupt, EOFError):
        print("\nStopped.", file=sys.stderr)
        return EXIT_DECLINED


if __name__ == "__main__":
    sys.exit(main())
