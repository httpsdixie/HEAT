#!/bin/sh
set -eu

ORCHID_DIR="$(cd "$(dirname "$0")/.." && pwd)"
VENV_DIR="$ORCHID_DIR/.venv"

echo ""
echo "  ORCHID — Linux Installer"
echo "  ========================"
echo ""

if ! command -v python3 >/dev/null 2>&1; then
    echo "  ERROR: Python 3 is not installed." >&2
    echo "         Install Python 3 and its venv support, then run this installer again." >&2
    exit 1
fi

if [ ! -f "$ORCHID_DIR/requirements.txt" ]; then
    echo "  ERROR: requirements.txt was not found in: $ORCHID_DIR" >&2
    exit 1
fi

if [ ! -x "$VENV_DIR/bin/python" ]; then
    echo "  Creating a private Python environment..."
    if ! python3 -m venv "$VENV_DIR"; then
        echo "  ERROR: Could not create the Python environment." >&2
        echo "         Install your Linux distribution's Python venv package, then rerun this script." >&2
        if command -v apt-get >/dev/null 2>&1; then
            echo "         On Debian or Ubuntu: sudo apt install python3-venv" >&2
        fi
        exit 1
    fi
fi

echo "  Installing project dependencies..."
"$VENV_DIR/bin/python" -m pip install -r "$ORCHID_DIR/requirements.txt"

echo ""
echo "  Installation complete."
echo "  Start ORCHID with: $ORCHID_DIR/start-dashboard.sh"
echo "  Optional auto-start: $ORCHID_DIR/setup/install-autostart-linux.sh"
echo ""
