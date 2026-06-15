#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/JosephCottingham/claude-config.git"
SUBMODULE_PATH=".claude-shared"

usage() {
    echo "Usage: $0 <target-project-path>"
    echo ""
    echo "Sets up claude-config as a git submodule in the target project"
    echo "and creates symlinks for skills, agents, CLAUDE.md, and .mcp.json."
    exit 1
}

if [ $# -lt 1 ]; then
    usage
fi

TARGET="$(cd "$1" && pwd)"

if [ ! -d "$TARGET/.git" ]; then
    echo "Error: $TARGET is not a git repository"
    exit 1
fi

echo "Setting up claude-config in: $TARGET"
echo ""

# Step 1: Add submodule if not already present
if [ ! -d "$TARGET/$SUBMODULE_PATH" ]; then
    echo "[1/5] Adding git submodule at $SUBMODULE_PATH..."
    git -C "$TARGET" submodule add "$REPO_URL" "$SUBMODULE_PATH"
else
    echo "[1/5] Submodule already exists, skipping."
fi

# Step 2: Create .claude/ directory
mkdir -p "$TARGET/.claude"
echo "[2/5] Ensured .claude/ directory exists."

# Step 3: Symlink skills
if [ -L "$TARGET/.claude/skills" ]; then
    echo "[3/5] Skills symlink already exists, skipping."
elif [ -d "$TARGET/.claude/skills" ]; then
    echo "[3/5] WARNING: .claude/skills/ is a real directory. Back it up and remove it to use the shared config."
else
    ln -s "../$SUBMODULE_PATH/skills" "$TARGET/.claude/skills"
    echo "[3/5] Symlinked .claude/skills -> ../$SUBMODULE_PATH/skills"
fi

# Step 4: Symlink agents
if [ -L "$TARGET/.claude/agents" ]; then
    echo "[4/5] Agents symlink already exists, skipping."
elif [ -d "$TARGET/.claude/agents" ]; then
    echo "[4/5] WARNING: .claude/agents/ is a real directory. Back it up and remove it to use the shared config."
else
    ln -s "../$SUBMODULE_PATH/agents" "$TARGET/.claude/agents"
    echo "[4/5] Symlinked .claude/agents -> ../$SUBMODULE_PATH/agents"
fi

# Step 5: Symlink CLAUDE.md
if [ -L "$TARGET/.claude/CLAUDE.md" ]; then
    echo "[5/5] CLAUDE.md symlink already exists, skipping."
elif [ -f "$TARGET/.claude/CLAUDE.md" ]; then
    echo "[5/5] WARNING: .claude/CLAUDE.md already exists as a file. Back it up and remove it to use the shared config."
else
    ln -s "../$SUBMODULE_PATH/CLAUDE.md" "$TARGET/.claude/CLAUDE.md"
    echo "[5/5] Symlinked .claude/CLAUDE.md -> ../$SUBMODULE_PATH/CLAUDE.md"
fi

# Step 6: Symlink .mcp.json
if [ -L "$TARGET/.mcp.json" ]; then
    echo "[6/5] .mcp.json symlink already exists, skipping."
elif [ -f "$TARGET/.mcp.json" ]; then
    echo "[6/5] WARNING: .mcp.json already exists as a file. Back it up and remove it to use the shared config."
else
    ln -s "$SUBMODULE_PATH/mcp.json" "$TARGET/.mcp.json"
    echo "[6/5] Symlinked .mcp.json -> $SUBMODULE_PATH/mcp.json"
fi

echo ""
echo "Done! Next steps:"
echo "  1. Review the changes: cd $TARGET && git status"
echo "  2. Commit: git add .claude-shared .claude/skills .claude/agents .claude/CLAUDE.md .mcp.json .gitmodules"
echo "  3. For project-specific rules, create .claude/CLAUDE.local.md (git-ignored)"
echo ""
echo "To update shared config later:"
echo "  cd $TARGET && git submodule update --remote .claude-shared && git add .claude-shared && git commit -m 'chore: update shared claude config'"
