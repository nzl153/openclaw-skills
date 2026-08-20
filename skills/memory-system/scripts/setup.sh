#!/bin/bash
# Memory System setup script

set -e

echo "Setting up Memory System..."

# Create directories
mkdir -p ~/.claw memory
echo "  ✅ Directories created"

# Symlink scripts
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
for script in "$SCRIPT_DIR"/*.py; do
    name=$(basename "$script")
    ln -sf "$script" "/usr/local/bin/${name%.py}" 2>/dev/null
    echo "  ✅ Linked $name"
done

# Initialize FTS index
python3 "$SCRIPT_DIR/search.py" 2>/dev/null || true

echo ""
echo "Memory System setup complete!"
echo "Try: remember 'hello' --short"
