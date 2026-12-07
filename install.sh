
#!/data/data/com.termux/files/usr/bin/bash
set -Eeuo pipefail

VERSION="1.0.0"
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo
echo "======================================"
echo "       TMX-TOOLKIT INSTALLER"
echo "              v${VERSION}"
echo "======================================"
echo

# Check Termux environment
if [[ -z "${PREFIX:-}" || "$PREFIX" != *"/com.termux/files/usr" ]]; then
    echo "[ERROR] This installer requires Termux."
    exit 1
fi

if ! command -v pkg >/dev/null 2>&1; then
    echo "[ERROR] Termux package manager (pkg) not found."
    exit 1
fi

echo "[1/5] Checking Python..."

if ! command -v python >/dev/null 2>&1; then
    echo "Python not found. Installing Python..."
    pkg install python -y
fi

if ! command -v python >/dev/null 2>&1; then
    echo "[ERROR] Python installation failed."
    exit 1
fi

echo "[2/5] Checking project files..."

if [[ ! -f "$PROJECT_DIR/main.py" ||
      ! -f "$PROJECT_DIR/modules/quickflow/cli.py" ||
      ! -f "$PROJECT_DIR/modules/termux_setup.py" ]]; then
    echo "[ERROR] Required TMX-Toolkit files are missing."
    exit 1
fi

echo "[3/5] Validating Python files..."

cd "$PROJECT_DIR"

if ! python -m compileall -q main.py modules; then
    echo "[ERROR] Python validation failed."
    exit 1
fi

export PYTHONPATH="$PROJECT_DIR${PYTHONPATH:+:$PYTHONPATH}"

echo "[4/5] Configuring Termux startup..."

python -c \
    "from modules.termux_setup import configure_termux_startup; configure_termux_startup()"

echo
echo "[5/5] Installing TMX launcher..."

python -c \
    "from modules.quickflow.command_manager import install_cli; install_cli()"

echo
echo "======================================"
echo "    TMX-TOOLKIT INSTALLED SUCCESSFULLY"
echo "======================================"
echo
echo "Project: $PROJECT_DIR"
echo
echo "Launch TMX-Toolkit using:"
echo "    tmx"
echo
echo "Other commands:"
echo "    tmx --help"
echo "    tmx --version"
echo
echo "Restart Termux to apply startup changes."
echo

