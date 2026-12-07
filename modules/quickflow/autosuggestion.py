
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


HOME = Path.home()

CONFIG_DIR = HOME / ".config" / "tmx-toolkit"
SETTINGS_FILE = CONFIG_DIR / "quickflow-settings.json"

BASHRC = HOME / ".bashrc"

BLE_DIR = HOME / ".local" / "share" / "tmx-toolkit" / "blesh"
BLE_SCRIPT = BLE_DIR / "ble.sh"

BLE_DOWNLOAD_URL = (
    "https://github.com/akinomyoga/ble.sh/"
    "releases/download/nightly/ble-nightly.tar.xz"
)

START_MARKER = "# >>> TMX-QUICKFLOW AUTOSUGGESTION START >>>"
END_MARKER = "# <<< TMX-QUICKFLOW AUTOSUGGESTION END <<<"

SHELL_START = "# >>> TMX-TOOLKIT SHELL START >>>"


# =========================================================
# SETTINGS
# =========================================================

def load_settings():
    """Load QuickFlow settings."""

    if not SETTINGS_FILE.exists():
        return {"autosuggestion": False}

    try:
        data = json.loads(
            SETTINGS_FILE.read_text(encoding="utf-8")
        )

        if not isinstance(data, dict):
            raise ValueError("Invalid settings format.")

        return {
            "autosuggestion": bool(
                data.get("autosuggestion", False)
            )
        }

    except (OSError, json.JSONDecodeError, ValueError) as error:
        raise RuntimeError(f"Cannot read settings: {error}")


def save_settings(settings):
    """Save settings using atomic replacement."""

    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=CONFIG_DIR,
            delete=False,
        ) as file:
            json.dump(settings, file, indent=4)
            file.write("\n")
            temp_path = Path(file.name)

        os.chmod(temp_path, 0o600)
        os.replace(temp_path, SETTINGS_FILE)

    except OSError:
        if temp_path and temp_path.exists():
            temp_path.unlink()
        raise


# =========================================================
# BLE.SH INSTALLATION
# =========================================================

def install_ble_sh():
    """Download and install official ble.sh into TMX directory."""

    if BLE_SCRIPT.is_file():
        return

    curl = shutil.which("curl")
    tar = shutil.which("tar")

    if not curl or not tar:
        raise RuntimeError(
            "Required commands missing. Run: pkg install curl tar xz-utils"
        )

    print("QuickFlow: ble.sh not found. Installing dependency...")

    BLE_DIR.parent.mkdir(parents=True, exist_ok=True)

    try:
        with tempfile.TemporaryDirectory(
            prefix="tmx-blesh-"
        ) as temp:
            temp_dir = Path(temp)
            archive = temp_dir / "ble-nightly.tar.xz"

            download = subprocess.run(
                [
                    curl,
                    "-fL",
                    "--retry", "2",
                    "--connect-timeout", "15",
                    "--max-time", "180",
                    "-o", str(archive),
                    BLE_DOWNLOAD_URL,
                ],
                capture_output=True,
                text=True,
                timeout=200,
            )

            if download.returncode != 0:
                detail = (
                    download.stderr.strip()
                    or "Download failed."
                )
                raise RuntimeError(detail)

            extract = subprocess.run(
                [
                    tar,
                    "-xJf",
                    str(archive),
                    "-C",
                    str(temp_dir),
                ],
                capture_output=True,
                text=True,
                timeout=120,
            )

            if extract.returncode != 0:
                detail = (
                    extract.stderr.strip()
                    or "Archive extraction failed."
                )
                raise RuntimeError(detail)

            source_script = next(
                temp_dir.glob("ble-nightly/ble.sh"),
                None,
            )

            if source_script is None or not source_script.is_file():
                raise RuntimeError(
                    "Downloaded archive does not contain ble.sh."
                )

            install = subprocess.run(
                [
                    "bash",
                    str(source_script),
                    "--install",
                    str(BLE_DIR.parent),
                ],
                capture_output=True,
                text=True,
                timeout=180,
            )

            if install.returncode != 0:
                detail = (
                    install.stderr.strip()
                    or install.stdout.strip()
                    or "ble.sh installation failed."
                )
                raise RuntimeError(detail)

        if not BLE_SCRIPT.is_file():
            raise RuntimeError(
                f"Installation finished but file is missing: {BLE_SCRIPT}"
            )

        print("QuickFlow: ble.sh installed successfully.")

    except subprocess.TimeoutExpired:
        raise RuntimeError(
            "ble.sh installation timed out. Check your internet connection."
        )

    except OSError as error:
        raise RuntimeError(
            f"Could not install ble.sh: {error}"
        )


# =========================================================
# SHELL BLOCK GENERATION
# =========================================================

def generate_shell_block():
    """
    Generate the managed ble.sh loading block.

    Important:
    ble.sh is sourced with --attach=none.
    The actual ble-attach command is managed by termux_setup.py
    and runs only after the TMX custom prompt is loaded.
    """

    return f'''{START_MARKER}

# Set USER before loading ble.sh.
: "${{USER:=$(id -un)}}"
export USER

# TMX QuickFlow inline autosuggestions
if [[ $- == *i* && -t 1 ]]; then
    TMX_BLE_SCRIPT="$HOME/.local/share/tmx-toolkit/blesh/ble.sh"

    if [[ -r "$TMX_BLE_SCRIPT" && -z "${{BLE_VERSION:-}}" ]]; then
        source -- "$TMX_BLE_SCRIPT" --attach=none
    fi
fi

{END_MARKER}
'''


# =========================================================
# BASHRC VALIDATION AND HELPERS
# =========================================================

def validate_shell_block(content):
    """Validate managed markers before editing .bashrc."""

    starts = content.count(START_MARKER)
    ends = content.count(END_MARKER)

    if starts != ends or starts > 1:
        raise RuntimeError(
            "Duplicate or incomplete autosuggestion markers."
        )

    if starts == 1:
        if content.index(START_MARKER) > content.index(END_MARKER):
            raise RuntimeError(
                "Invalid autosuggestion marker order."
            )


def remove_shell_block(content):
    """Remove the existing QuickFlow block."""

    validate_shell_block(content)

    if START_MARKER not in content:
        return content

    start = content.index(START_MARKER)
    end = (
        content.index(END_MARKER)
        + len(END_MARKER)
    )

    return content[:start] + content[end:]


def insert_before_tmx_startup(content, block):
    """
    Insert QuickFlow before TMX startup and ble attachment.

    This ensures ble.sh is loaded before the custom prompt,
    while ble-attach remains the final startup operation.
    """

    marker_count = content.count(SHELL_START)

    if marker_count > 1:
        raise RuntimeError(
            "Duplicate TMX startup markers in .bashrc."
        )

    if marker_count == 1:
        position = content.index(SHELL_START)

        before = content[:position].rstrip()
        after = content[position:].lstrip("\n")

        if before:
            return before + "\n\n" + block.strip() + "\n\n" + after

        return block.strip() + "\n\n" + after

    updated = content.rstrip()

    if updated:
        updated += "\n\n"

    return updated + block.strip() + "\n"


# =========================================================
# SAFE FILE WRITING
# =========================================================

def atomic_write(path, content, mode=0o644):
    """Write a file safely using atomic replacement."""

    path.parent.mkdir(parents=True, exist_ok=True)

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            delete=False,
        ) as file:
            file.write(content)
            temp_path = Path(file.name)

        os.chmod(temp_path, mode)
        os.replace(temp_path, path)

    except OSError:
        if temp_path and temp_path.exists():
            temp_path.unlink()
        raise


# =========================================================
# BASHRC UPDATE
# =========================================================

def update_bashrc(enabled):
    """
    Add or remove only the TMX autosuggestion block.

    When enabled, the block is always placed before the
    TMX startup and final ble-attach sections.
    """

    content = (
        BASHRC.read_text(encoding="utf-8")
        if BASHRC.exists()
        else ""
    )

    validate_shell_block(content)

    # Remove the old block first so it can be repositioned.
    updated = remove_shell_block(content)

    if enabled:
        if not BLE_SCRIPT.is_file():
            raise RuntimeError(
                f"ble.sh installation not found: {BLE_SCRIPT}"
            )

        new_block = generate_shell_block()

        updated = insert_before_tmx_startup(
            updated,
            new_block
        )

    if updated != content:
        backup = BASHRC.with_name(
            ".bashrc.tmx-autosuggestion-backup"
        )

        if BASHRC.exists() and not backup.exists():
            shutil.copy2(BASHRC, backup)

        mode = (
            BASHRC.stat().st_mode
            if BASHRC.exists()
            else 0o644
        )

        atomic_write(BASHRC, updated, mode)


# =========================================================
# ENABLE / DISABLE
# =========================================================

def enable_autosuggestion():
    """Install dependency if needed, then enable autosuggestions."""

    settings = load_settings()

    install_ble_sh()
    update_bashrc(True)

    settings["autosuggestion"] = True
    save_settings(settings)

    print("QuickFlow autosuggestion enabled.")
    print("Open a new interactive Bash session to activate it.")


def disable_autosuggestion():
    """Disable autosuggestions."""

    settings = load_settings()

    update_bashrc(False)

    settings["autosuggestion"] = False
    save_settings(settings)

    print("QuickFlow autosuggestion disabled.")
    print("Open a new Bash session to apply the change.")


def toggle_autosuggestion():
    """Toggle autosuggestions ON/OFF."""

    settings = load_settings()

    if settings["autosuggestion"]:
        disable_autosuggestion()
    else:
        enable_autosuggestion()


def is_autosuggestion_enabled():
    """Return the saved autosuggestion state."""

    return load_settings()["autosuggestion"]


# =========================================================
# COMMAND LINE TEST
# =========================================================

if __name__ == "__main__":
    print(
        "Autosuggestion:",
        "ON" if is_autosuggestion_enabled() else "OFF"
    )

