#!/usr/bin/env bash
# ─────────────────────────────────────────────
#  AI Classes Schedule Widget — launcher script
# ─────────────────────────────────────────────

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WIDGET="$SCRIPT_DIR/widget.py"

# ── 1. Locate Python 3 ────────────────────────
find_python() {
    for cmd in python3 python; do
        if command -v "$cmd" &>/dev/null; then
            ver=$("$cmd" -c 'import sys; print(sys.version_info[:2])')
            if "$cmd" -c 'import sys; sys.exit(0 if sys.version_info >= (3,9) else 1)' 2>/dev/null; then
                echo "$cmd"
                return 0
            fi
        fi
    done
    return 1
}

PY=$(find_python) || {
    echo "ERROR: Python 3.9+ is required but was not found."
    echo "Install it with:  brew install python3"
    exit 1
}

# ── 2. Check tkinter is available ────────────
"$PY" -c "import tkinter" 2>/dev/null || {
    echo "ERROR: tkinter is not available in $PY."
    echo ""
    echo "Fix options:"
    echo "  • Homebrew Python:  brew install python-tk"
    echo "  • Or install Python from https://www.python.org (includes tkinter)"
    exit 1
}

# ── 3. Launch widget ─────────────────────────
echo "Starting AI Classes widget …"
exec "$PY" "$WIDGET" "$@"
