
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

echo "[1/5] Installing required packages..."

if ! pkg install -y python curl tar xz-utils; then
    echo "[ERROR] Required package installation failed."
    exit 1
fi

for command_name in python curl tar; do
    if ! command -v "$command_name" >/dev/null 2>&1; then
        echo "[ERROR] Required command missing: $command_name"
        exit 1
    fi
done

echo
echo "[2/5] Checking project files..."

REQUIRED_FILES=(
    "main.py"
    "modules/termux_setup.py"
    "modules/quickflow/cli.py"
    "modules/quickflow/command_manager.py"
    "modules/quickflow/autosuggestion.py"
)

for file in "${REQUIRED_FILES[@]}"; do
    if [[ ! -f "$PROJECT_DIR/$file" ]]; then
        echo "[ERROR] Required file missing: $file"
        exit 1
    fi
done

cd "$PROJECT_DIR"

echo
echo "[3/5] Validating Python modules..."

if ! python -m compileall -q main.py modules; then
    echo "[ERROR] Python validation failed."
    exit 1
fi

export PYTHONPATH="$PROJECT_DIR${PYTHONPATH:+:$PYTHONPATH}"

echo
echo "[4/5] Configuring TMX-TOOLKIT startup..."

python - <<'PY'
from modules.termux_setup import configure_termux_startup

success = configure_termux_startup()

if not success:
    raise SystemExit("TMX startup configuration failed.")
PY

echo
echo "[5/5] Installing QuickFlow and TMX launcher..."

# Install ble.sh and synchronize its startup configuration
# with the saved QuickFlow setting.
python - <<'PY'
from modules.quickflow.autosuggestion import (
    install_ble_sh,
    load_settings,
    update_bashrc,
)

try:
    install_ble_sh()

    settings = load_settings()

    update_bashrc(
        settings["autosuggestion"]
    )

    print("QuickFlow startup configuration synchronized.")

except Exception as error:
    print()
    print("[WARNING] QuickFlow dependency/configuration could not be synchronized.")
    print(f"[DETAIL] {error}")
    print("[INFO] You can retry by enabling Autosuggestion in QuickFlow.")
PY

# Install TMX command launcher
python - <<'PY'
from modules.quickflow.command_manager import install_cli

install_cli()
PY

echo
echo "======================================"
echo "    TMX-TOOLKIT INSTALLED SUCCESSFULLY"
echo "======================================"
echo
echo "Project: $PROJECT_DIR"
echo
echo "Installed dependencies:"
echo "    Python"
echo "    curl"
echo "    tar"
echo "    xz-utils"
echo "    ble.sh (QuickFlow)"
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

