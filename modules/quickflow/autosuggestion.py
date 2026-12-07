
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


def generate_shell_block():
    """Generate the managed ble.sh startup block."""

    return f'''{START_MARKER}

# TMX QuickFlow inline autosuggestions
if [[ $- == *i* && -t 1 ]]; then
    if [[ -z "${{TMX_BLE_LOADED:-}}" ]]; then
        TMX_BLE_SCRIPT="$HOME/.local/share/tmx-toolkit/blesh/ble.sh"

        if [[ -r "$TMX_BLE_SCRIPT" ]]; then
            source -- "$TMX_BLE_SCRIPT" --attach=none

            if declare -F ble-attach >/dev/null; then
                ble-attach
                TMX_BLE_LOADED=1
            else
                echo "TMX: ble.sh could not initialize." >&2
            fi
        else
            echo "TMX: ble.sh installation not found." >&2
        fi
    fi
fi

{END_MARKER}
'''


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
            raise RuntimeError("Invalid autosuggestion marker order.")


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


def update_bashrc(enabled):
    """Add or remove only the TMX autosuggestion block."""

    content = (
        BASHRC.read_text(encoding="utf-8")
        if BASHRC.exists()
        else ""
    )

    validate_shell_block(content)

    if enabled:
        if not BLE_SCRIPT.is_file():
            raise RuntimeError(
                f"ble.sh installation not found: {BLE_SCRIPT}"
            )

        new_block = generate_shell_block()

        if START_MARKER in content:
            start = content.index(START_MARKER)
            end = (
                content.index(END_MARKER)
                + len(END_MARKER)
            )

            updated = (
                content[:start]
                + new_block.rstrip()
                + content[end:]
            )

        else:
            updated = content

            if updated and not updated.endswith("\n"):
                updated += "\n"

            updated += "\n" + new_block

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

    else:
        if START_MARKER not in content:
            return

        start = content.index(START_MARKER)
        end = (
            content.index(END_MARKER)
            + len(END_MARKER)
        )

        updated = content[:start] + content[end:]

        if updated != content:
            mode = (
                BASHRC.stat().st_mode
                if BASHRC.exists()
                else 0o644
            )

            atomic_write(BASHRC, updated, mode)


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


if __name__ == "__main__":
    print(
        "Autosuggestion:",
        "ON" if is_autosuggestion_enabled() else "OFF"
    )

