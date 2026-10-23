#!/usr/bin/env bash
set -euo pipefail

REPO_URL="https://github.com/JosephCottingham/claude-config.git"
SUBMODULE_PATH=".claude-shared"

usage() {
    echo "Usage: $0 <target-project-path>"
    echo ""
    echo "Sets up claude-config as a git submodule in the target project"
    echo "and creates symlinks for skills, agents, templates, sops, CLAUDE.md, settings.json, and .mcp.json."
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

TOTAL_STEPS=9

# Step 1: Add submodule if not already present
if [ ! -d "$TARGET/$SUBMODULE_PATH" ]; then
    echo "[1/$TOTAL_STEPS] Adding git submodule at $SUBMODULE_PATH..."
    git -C "$TARGET" submodule add "$REPO_URL" "$SUBMODULE_PATH"
else
    echo "[1/$TOTAL_STEPS] Submodule already exists, skipping."
fi

# Step 2: Create .claude/ directory
mkdir -p "$TARGET/.claude"
echo "[2/$TOTAL_STEPS] Ensured .claude/ directory exists."

# Step 3: Symlink skills
if [ -L "$TARGET/.claude/skills" ]; then
    echo "[3/$TOTAL_STEPS] Skills symlink already exists, skipping."
elif [ -d "$TARGET/.claude/skills" ]; then
    echo "[3/$TOTAL_STEPS] WARNING: .claude/skills/ is a real directory. Back it up and remove it to use the shared config."
else
    ln -s "../$SUBMODULE_PATH/skills" "$TARGET/.claude/skills"
    echo "[3/$TOTAL_STEPS] Symlinked .claude/skills -> ../$SUBMODULE_PATH/skills"
fi

# Step 4: Symlink agents
if [ -L "$TARGET/.claude/agents" ]; then
    echo "[4/$TOTAL_STEPS] Agents symlink already exists, skipping."
elif [ -d "$TARGET/.claude/agents" ]; then
    echo "[4/$TOTAL_STEPS] WARNING: .claude/agents/ is a real directory. Back it up and remove it to use the shared config."
else
    ln -s "../$SUBMODULE_PATH/agents" "$TARGET/.claude/agents"
    echo "[4/$TOTAL_STEPS] Symlinked .claude/agents -> ../$SUBMODULE_PATH/agents"
fi

# Step 5: Symlink templates
if [ -L "$TARGET/.claude/templates" ]; then
    echo "[5/$TOTAL_STEPS] Templates symlink already exists, skipping."
elif [ -d "$TARGET/.claude/templates" ]; then
    echo "[5/$TOTAL_STEPS] WARNING: .claude/templates/ is a real directory. Back it up and remove it to use the shared config."
else
    ln -s "../$SUBMODULE_PATH/templates" "$TARGET/.claude/templates"
    echo "[5/$TOTAL_STEPS] Symlinked .claude/templates -> ../$SUBMODULE_PATH/templates"
fi

# Step 6: Symlink sops
if [ -L "$TARGET/.claude/sops" ]; then
    echo "[6/$TOTAL_STEPS] Sops symlink already exists, skipping."
elif [ -d "$TARGET/.claude/sops" ]; then
    echo "[6/$TOTAL_STEPS] WARNING: .claude/sops/ is a real directory. Back it up and remove it to use the shared config."
else
    ln -s "../$SUBMODULE_PATH/sops" "$TARGET/.claude/sops"
    echo "[6/$TOTAL_STEPS] Symlinked .claude/sops -> ../$SUBMODULE_PATH/sops"
fi

# Step 7: Symlink CLAUDE.md
if [ -L "$TARGET/.claude/CLAUDE.md" ]; then
    echo "[7/$TOTAL_STEPS] CLAUDE.md symlink already exists, skipping."
elif [ -f "$TARGET/.claude/CLAUDE.md" ]; then
    echo "[7/$TOTAL_STEPS] WARNING: .claude/CLAUDE.md already exists as a file. Back it up and remove it to use the shared config."
else
    ln -s "../$SUBMODULE_PATH/CLAUDE.md" "$TARGET/.claude/CLAUDE.md"
    echo "[7/$TOTAL_STEPS] Symlinked .claude/CLAUDE.md -> ../$SUBMODULE_PATH/CLAUDE.md"
fi

# Step 8: Symlink .mcp.json
if [ -L "$TARGET/.mcp.json" ]; then
    echo "[8/$TOTAL_STEPS] .mcp.json symlink already exists, skipping."
elif [ -f "$TARGET/.mcp.json" ]; then
    echo "[8/$TOTAL_STEPS] WARNING: .mcp.json already exists as a file. Back it up and remove it to use the shared config."
else
    ln -s "$SUBMODULE_PATH/mcp.json" "$TARGET/.mcp.json"
    echo "[8/$TOTAL_STEPS] Symlinked .mcp.json -> $SUBMODULE_PATH/mcp.json"
fi

# Step 9: Symlink settings.json
if [ -L "$TARGET/.claude/settings.json" ]; then
    echo "[9/$TOTAL_STEPS] settings.json symlink already exists, skipping."
elif [ -f "$TARGET/.claude/settings.json" ]; then
    echo "[9/$TOTAL_STEPS] WARNING: .claude/settings.json already exists as a file. Back it up and remove it to use the shared config."
else
    ln -s "../$SUBMODULE_PATH/settings.json" "$TARGET/.claude/settings.json"
    echo "[9/$TOTAL_STEPS] Symlinked .claude/settings.json -> ../$SUBMODULE_PATH/settings.json"
fi

echo ""
echo "Done! Next steps:"
echo "  1. Review the changes: cd $TARGET && git status"
echo "  2. Commit: git add .claude-shared .claude/skills .claude/agents .claude/templates .claude/sops .claude/CLAUDE.md .claude/settings.json .mcp.json .gitmodules"
echo "  3. For project-specific rules, create .claude/CLAUDE.local.md (git-ignored)"
echo ""
echo "To update shared config later:"
echo "  cd $TARGET && git submodule update --remote .claude-shared && git add .claude-shared && git commit -m 'chore: update shared claude config'"
