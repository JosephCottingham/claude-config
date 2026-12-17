#!/usr/bin/env bash
set -euo pipefail

# Bootstrap Claude Code on a fresh EC2 instance.
# Installs the CLI, configures AWS profile for Bedrock, sets shell env, installs the
# code-agents command, and installs the document tools (Tectonic, poppler-utils, LibreOffice)
# for the documents skill.
#
# Prerequisites:
#   - EC2 instance with IAM role granting bedrock:InvokeModel* permissions
#   - Internet access (for downloading Claude Code)
#
# Usage:
#   curl -sL <raw-url-to-this-script> | bash
#   # or
#   ./scripts/ec2-bootstrap.sh

CLAUDE_BIN="$HOME/.local/bin/claude"
AWS_CONFIG="$HOME/.aws/config"
PROFILE_NAME="ec2"
REGION="${AWS_DEFAULT_REGION:-us-east-1}"
MODEL="${ANTHROPIC_MODEL:-us.anthropic.claude-opus-4-6-v1}"
TECTONIC_VERSION="${TECTONIC_VERSION:-0.15.0}"
CODE_AGENTS_REPO="git+https://github.com/JosephCottingham/claude-config"
SETUP_FILE="$HOME/claude_setup"

echo "=== Claude Code EC2 Bootstrap ==="
echo ""

# Step 1: Install Claude Code (native method)
if command -v claude &>/dev/null; then
    echo "[1/6] Claude Code already installed: $(claude --version 2>/dev/null || echo 'unknown version')"
else
    echo "[1/6] Installing Claude Code..."
    curl -fsSL https://claude.ai/install.sh | bash
    # Ensure ~/.local/bin is on PATH for this session
    export PATH="$HOME/.local/bin:$PATH"
    if command -v claude &>/dev/null; then
        echo "      Installed: $(claude --version)"
    else
        echo "ERROR: Claude Code installation failed. Check network access."
        exit 1
    fi
fi

# Step 2: Configure AWS profile for EC2 instance metadata credentials
echo "[2/6] Configuring AWS profile '$PROFILE_NAME' for EC2 instance metadata..."
mkdir -p "$(dirname "$AWS_CONFIG")"

if grep -q "\[profile $PROFILE_NAME\]" "$AWS_CONFIG" 2>/dev/null; then
    echo "      Profile '$PROFILE_NAME' already exists in $AWS_CONFIG"
else
    cat >> "$AWS_CONFIG" <<EOF

[profile $PROFILE_NAME]
credential_source = Ec2InstanceMetadata
region = $REGION
output = json
EOF
    echo "      Added profile '$PROFILE_NAME' (credential_source = Ec2InstanceMetadata)"
fi

# Step 3: Create the claude_setup source file
echo "[3/6] Writing $SETUP_FILE..."
cat > "$SETUP_FILE" <<EOF
#!/bin/bash
# Claude Code AWS Bedrock Setup
# Usage: source claude_setup (or . claude_setup)

export AWS_DEFAULT_REGION="$REGION"
export AWS_PROFILE=$PROFILE_NAME
export CLAUDE_CODE_AWS_PROFILE=$PROFILE_NAME
export ANTHROPIC_MODEL='$MODEL'
export CLAUDE_CODE_USE_BEDROCK=1

echo "Claude Code environment variables set:"
echo "  AWS_DEFAULT_REGION=\$AWS_DEFAULT_REGION"
echo "  AWS_PROFILE=\$AWS_PROFILE"
echo "  CLAUDE_CODE_AWS_PROFILE=\$CLAUDE_CODE_AWS_PROFILE"
echo "  ANTHROPIC_MODEL=\$ANTHROPIC_MODEL"
echo "  CLAUDE_CODE_USE_BEDROCK=\$CLAUDE_CODE_USE_BEDROCK"
EOF
chmod +x "$SETUP_FILE"

# Step 4: Add alias and PATH to shell profile
SHELL_RC="$HOME/.bashrc"
if [ -n "${ZSH_VERSION:-}" ] || [ "$(basename "${SHELL:-}")" = "zsh" ]; then
    SHELL_RC="$HOME/.zshrc"
fi

NEEDS_UPDATE=false

if ! grep -q 'claude_setup' "$SHELL_RC" 2>/dev/null; then
    NEEDS_UPDATE=true
fi

if ! grep -q '.local/bin' "$SHELL_RC" 2>/dev/null; then
    NEEDS_UPDATE=true
fi

if [ "$NEEDS_UPDATE" = true ]; then
    echo "[4/6] Updating $SHELL_RC..."
    {
        echo ""
        echo "# Claude Code"
        grep -q '.local/bin' "$SHELL_RC" 2>/dev/null || echo 'export PATH="$HOME/.local/bin:$PATH"'
        grep -q 'claude_setup' "$SHELL_RC" 2>/dev/null || echo "alias claude_setup='source ~/claude_setup'"
    } >> "$SHELL_RC"
    echo "      Added PATH and claude_setup alias."
else
    echo "[4/6] Shell profile already configured."
fi

# Step 5: code-agents command (syncs the shared config into a project)
if command -v code-agents &>/dev/null; then
    echo "[5/6] code-agents already installed."
elif command -v uv &>/dev/null; then
    echo "[5/6] Installing code-agents..."
    uv tool install "$CODE_AGENTS_REPO"
else
    echo "[5/6] WARNING: uv is not installed, so code-agents was skipped. See https://docs.astral.sh/uv/"
fi

# Step 6: Document tools for the documents skill (LaTeX, PDF text and images, DOCX and PPTX rendering)
if command -v tectonic &>/dev/null || [ -x "$HOME/.local/bin/tectonic" ]; then
    echo "[6/6] Tectonic already installed."
else
    case "$(uname -m)" in
        x86_64) TECTONIC_ARCH="x86_64-unknown-linux-musl" ;;
        aarch64) TECTONIC_ARCH="aarch64-unknown-linux-musl" ;;
        *) TECTONIC_ARCH="" ;;
    esac
    if [ -z "$TECTONIC_ARCH" ]; then
        echo "[6/6] WARNING: no Tectonic build for $(uname -m). Install it manually."
    else
        echo "[6/6] Installing Tectonic $TECTONIC_VERSION to ~/.local/bin..."
        mkdir -p "$HOME/.local/bin"
        curl --proto '=https' --tlsv1.2 -fsSL \
            "https://github.com/tectonic-typesetting/tectonic/releases/download/tectonic%40${TECTONIC_VERSION}/tectonic-${TECTONIC_VERSION}-${TECTONIC_ARCH}.tar.gz" \
            | tar -xz -C "$HOME/.local/bin" tectonic
    fi
fi
if command -v pdftoppm &>/dev/null && command -v soffice &>/dev/null; then
    echo "      poppler-utils and LibreOffice already installed."
elif command -v apt-get &>/dev/null; then
    echo "      Installing poppler-utils and headless LibreOffice (Impress, Writer)..."
    sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends poppler-utils libreoffice-impress libreoffice-writer
else
    echo "      WARNING: install poppler-utils and LibreOffice manually for doc.py qa."
fi

if command -v code-agents &>/dev/null; then
    echo ""
    code-agents doctor || true
fi

echo ""
echo "=== Bootstrap complete ==="
echo ""
echo "Next steps:"
echo "  1. Source the setup:  source ~/claude_setup"
echo "  2. Run Claude Code:   claude"
echo ""
echo "To use in a new shell automatically, add 'source ~/claude_setup' to your $SHELL_RC"
echo "(or just run 'claude_setup' since the alias is already set)."
