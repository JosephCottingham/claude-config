#!/usr/bin/env bash
set -euo pipefail

# Bootstrap Claude Code on a fresh EC2 instance.
# Installs the CLI, configures AWS profile for Bedrock, and sets shell env.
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
SETUP_FILE="$HOME/claude_setup"

echo "=== Claude Code EC2 Bootstrap ==="
echo ""

# Step 1: Install Claude Code (native method)
if command -v claude &>/dev/null; then
    echo "[1/4] Claude Code already installed: $(claude --version 2>/dev/null || echo 'unknown version')"
else
    echo "[1/4] Installing Claude Code..."
    curl -fsSL https://cli.claude.ai/install.sh | bash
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
echo "[2/4] Configuring AWS profile '$PROFILE_NAME' for EC2 instance metadata..."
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
echo "[3/4] Writing $SETUP_FILE..."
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
    echo "[4/4] Updating $SHELL_RC..."
    {
        echo ""
        echo "# Claude Code"
        grep -q '.local/bin' "$SHELL_RC" 2>/dev/null || echo 'export PATH="$HOME/.local/bin:$PATH"'
        grep -q 'claude_setup' "$SHELL_RC" 2>/dev/null || echo "alias claude_setup='source ~/claude_setup'"
    } >> "$SHELL_RC"
    echo "      Added PATH and claude_setup alias."
else
    echo "[4/4] Shell profile already configured."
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
