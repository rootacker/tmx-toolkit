
import os
import re
import shutil
import stat
import tempfile
from pathlib import Path


# =========================================================
# TMX TOOLKIT STARTUP MARKERS
# =========================================================

START_MARKER = "# >>> TMX-TOOLKIT START >>>"
END_MARKER = "# <<< TMX-TOOLKIT END <<<"

BANNER_START = "# >>> TMX-TOOLKIT BANNER START >>>"
BANNER_END = "# <<< TMX-TOOLKIT BANNER END <<<"

PROFILE_START = "# >>> TMX-TOOLKIT PROFILE START >>>"
PROFILE_END = "# <<< TMX-TOOLKIT PROFILE END <<<"

SHELL_START = "# >>> TMX-TOOLKIT SHELL START >>>"
SHELL_END = "# <<< TMX-TOOLKIT SHELL END <<<"

PROMPT_START = "# >>> TMX PROMPT RESTORE >>>"
PROMPT_END = "# <<< TMX PROMPT RESTORE <<<"

BLE_ATTACH_START = "# >>> TMX BLE ATTACH >>>"
BLE_ATTACH_END = "# <<< TMX BLE ATTACH <<<"


# =========================================================
# SAFE FILE OPERATIONS
# =========================================================

def create_backup(file_path):
    """Create one backup without overwriting an older backup."""

    file_path = Path(file_path)

    if not file_path.is_file():
        return

    backup = file_path.with_name(
        file_path.name + ".tmx-backup"
    )

    if not backup.exists():
        shutil.copy2(file_path, backup)


def atomic_write(file_path, content):
    """Safely replace a text file using atomic writing."""

    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    old_mode = None

    if file_path.exists():
        old_mode = stat.S_IMODE(file_path.stat().st_mode)

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=file_path.parent,
            delete=False
        ) as temp_file:
            temp_file.write(content)
            temp_path = Path(temp_file.name)

        if old_mode is not None:
            os.chmod(temp_path, old_mode)

        os.replace(temp_path, file_path)

    except OSError:
        if temp_path and temp_path.exists():
            temp_path.unlink()
        raise


def remove_managed_block(content, start_marker, end_marker):
    """Remove one existing managed block safely."""

    start_count = content.count(start_marker)
    end_count = content.count(end_marker)

    if start_count == 0 and end_count == 0:
        return content

    if start_count != 1 or end_count != 1:
        raise RuntimeError(
            f"Duplicate or incomplete markers: {start_marker}"
        )

    start = content.index(start_marker)
    end = content.index(end_marker)

    if end < start:
        raise RuntimeError(
            f"Invalid marker order: {start_marker}"
        )

    end += len(end_marker)

    return content[:start] + content[end:]


def install_managed_block(
    content,
    start_marker,
    end_marker,
    block
):
    """Replace an existing managed block or append a new one."""

    content = remove_managed_block(
        content,
        start_marker,
        end_marker
    )

    if content and not content.endswith("\n"):
        content += "\n"

    if content.strip():
        content += "\n"

    content += block.strip() + "\n"

    return content


# =========================================================
# TERMUX MOTD CONFIGURATION
# =========================================================

def configure_motd(prefix):
    """Disable the default Termux MOTD after creating a backup."""

    motd = Path(prefix) / "etc" / "motd"

    if not motd.is_file():
        print("Termux MOTD file not found. Skipping MOTD setup.")
        return False

    try:
        if motd.read_text(encoding="utf-8") == "":
            print("Termux default MOTD is already disabled.")
            return True

        create_backup(motd)
        atomic_write(motd, "")

        print("Termux default MOTD disabled.")
        print(f"MOTD backup: {motd}.tmx-backup")

        return True

    except (OSError, UnicodeError) as error:
        print(f"Unable to disable Termux MOTD: {error}")
        return False


# =========================================================
# BANNER INSTALLATION
# =========================================================

def install_banner(project_root, home):
    """Install the default skull without overwriting a custom banner."""

    source = project_root / "assets" / "banners" / "skull.txt"

    banner_dir = home / "tmx-toolkit-banners"
    destination = banner_dir / "skull.txt"
    original_skull = banner_dir / "skull-original.txt"

    if not source.is_file():
        print(f"Banner asset not found: {source}")
        return False

    try:
        banner_dir.mkdir(parents=True, exist_ok=True)

        if not destination.exists():
            shutil.copy2(source, destination)
            print("Default skull banner installed.")
        else:
            print("Existing personal banner preserved.")

        if not original_skull.exists():
            shutil.copy2(source, original_skull)

        return True

    except OSError as error:
        print(f"Unable to install banner: {error}")
        return False


# =========================================================
# BASH STARTUP CONFIGURATION
# =========================================================

def configure_bashrc(home):
    """
    Configure startup in the correct order:

    1. Existing user and QuickFlow configuration
    2. TMX welcome message and banner
    3. Saved custom prompt
    4. Prompt restoration
    5. ble.sh final attachment

    QuickFlow is responsible for sourcing ble.sh with
    --attach=none before this managed startup section.
    """

    bashrc = home / ".bashrc"

    try:
        content = (
            bashrc.read_text(encoding="utf-8")
            if bashrc.exists()
            else ""
        )

        # Remove legacy TMX blocks.
        legacy_blocks = [
            (BANNER_START, BANNER_END),
            (START_MARKER, END_MARKER),
            (SHELL_START, SHELL_END),
            (PROMPT_START, PROMPT_END),
            (BLE_ATTACH_START, BLE_ATTACH_END),
        ]

        for start_marker, end_marker in legacy_blocks:
            content = remove_managed_block(
                content,
                start_marker,
                end_marker
            )

        # TMX welcome, banner and saved prompt.
        startup_code = f'''{SHELL_START}

# TMX Toolkit interactive startup
if [[ $- == *i* && -t 1 && -z "${{TMX_TOOLKIT_STARTED:-}}" ]]; then
    TMX_TOOLKIT_STARTED=1

    # Custom welcome name
    TMX_NAME_FILE="$HOME/.tmx-toolkit-name"

    if [[ -r "$TMX_NAME_FILE" ]]; then
        IFS= read -r TMX_NAME < "$TMX_NAME_FILE"

        if [[ -n "$TMX_NAME" ]]; then
            printf '\\nWelcome back, %s!\\n\\n' "$TMX_NAME"
        fi
    fi

    # Custom banner
    TMX_BANNER_FILE="$HOME/tmx-toolkit-banners/skull.txt"

    if [[ -r "$TMX_BANNER_FILE" ]]; then
        printf '\\033[1;31m'
        cat "$TMX_BANNER_FILE"
        printf '\\033[0m\\n'
    fi

    # Custom prompt
    TMX_PROMPT_FILE="$HOME/.tmx-toolkit-prompt.sh"

    if [[ -r "$TMX_PROMPT_FILE" ]]; then
        source "$TMX_PROMPT_FILE"
    fi
fi

{SHELL_END}
'''

        content = install_managed_block(
            content,
            SHELL_START,
            SHELL_END,
            startup_code
        )

        # Restore saved prompt after startup configuration.
        prompt_code = f'''{PROMPT_START}

# Restore the saved TMX prompt before ble.sh attachment.
if [[ $- == *i* && -r "$HOME/.tmx-toolkit-prompt.sh" ]]; then
    source "$HOME/.tmx-toolkit-prompt.sh"
fi

{PROMPT_END}
'''

        content = install_managed_block(
            content,
            PROMPT_START,
            PROMPT_END,
            prompt_code
        )

        # ble-attach must always be the final TMX startup action.
        attach_code = f'''{BLE_ATTACH_START}

# Attach ble.sh only after the custom prompt is configured.
if [[ $- == *i* && -t 1 && -n "${{BLE_VERSION:-}}" ]]; then
    if declare -F ble-attach >/dev/null; then
        ble-attach
    fi
fi

{BLE_ATTACH_END}
'''

        content = install_managed_block(
            content,
            BLE_ATTACH_START,
            BLE_ATTACH_END,
            attach_code
        )

        current = (
            bashrc.read_text(encoding="utf-8")
            if bashrc.exists()
            else ""
        )

        if content != current:
            create_backup(bashrc)
            atomic_write(bashrc, content)

        print("TMX Bash startup configuration installed.")
        print("Custom prompt will load before ble.sh attachment.")

        return True

    except (OSError, RuntimeError) as error:
        print(f"Unable to configure .bashrc: {error}")
        return False


# =========================================================
# BASH PROFILE CONFIGURATION
# =========================================================

def configure_profile(home):
    """Make sure login Bash loads .bashrc."""

    profile = home / ".bash_profile"

    try:
        original = (
            profile.read_text(encoding="utf-8")
            if profile.exists()
            else ""
        )

        content = original

        content = remove_managed_block(
            content,
            START_MARKER,
            END_MARKER
        )

        content = remove_managed_block(
            content,
            PROFILE_START,
            PROFILE_END
        )

        source_pattern = re.compile(
            r"""^\s*(?:source|\.)\s+["']?(?:\$HOME/\.bashrc|~/\.bashrc)["']?\s*(?:#.*)?$""",
            re.MULTILINE
        )

        if not source_pattern.search(content):
            profile_code = f'''{PROFILE_START}

# Load interactive Bash configuration.
if [ -f "$HOME/.bashrc" ]; then
    source "$HOME/.bashrc"
fi

{PROFILE_END}
'''

            content = install_managed_block(
                content,
                PROFILE_START,
                PROFILE_END,
                profile_code
            )

        if content != original:
            create_backup(profile)
            atomic_write(profile, content)

        print("TMX Bash profile configuration installed.")
        return True

    except (OSError, RuntimeError) as error:
        print(f"Unable to configure .bash_profile: {error}")
        return False


# =========================================================
# MAIN STARTUP CONFIGURATION
# =========================================================

def configure_termux_startup():
    """Configure TMX Toolkit startup in Termux."""

    prefix = os.environ.get("PREFIX", "")

    is_termux = (
        bool(os.environ.get("TERMUX_VERSION"))
        or "com.termux" in prefix
    )

    if not is_termux:
        print("TMX startup setup skipped: not running in Termux.")
        return False

    home = Path.home()
    project_root = Path(__file__).resolve().parents[1]

    print("\nConfiguring TMX Toolkit startup...\n")

    configure_motd(prefix)
    install_banner(project_root, home)
    configure_profile(home)
    configure_bashrc(home)

    print("\nTMX Toolkit startup setup completed.")
    print("Restart Termux to apply startup changes.\n")

    return True

