import os
import shutil
from pathlib import Path


START_MARKER = "# >>> TMX-TOOLKIT START >>>"
END_MARKER = "# <<< TMX-TOOLKIT END <<<"

BANNER_START = "# >>> TMX-TOOLKIT BANNER START >>>"
BANNER_END = "# <<< TMX-TOOLKIT BANNER END <<<"


def update_managed_block(file_path, start_marker, end_marker, code):
    """Safely install or update a marked configuration block."""

    file_path = Path(file_path)

    content = (
        file_path.read_text(encoding="utf-8")
        if file_path.exists()
        else ""
    )

    start_count = content.count(start_marker)
    end_count = content.count(end_marker)

    if start_count != end_count or start_count > 1:
        raise RuntimeError(
            f"Duplicate or incomplete markers in {file_path}"
        )

    if start_count == 1:
        start = content.index(start_marker)
        end = content.index(end_marker) + len(end_marker)

        updated = content[:start] + code.rstrip() + content[end:]

    else:
        updated = content

        if updated and not updated.endswith("\n"):
            updated += "\n"

        updated += "\n" + code.rstrip() + "\n"

    if updated != content:
        backup = file_path.with_name(
            file_path.name + ".tmx-backup"
        )

        if file_path.exists() and not backup.exists():
            shutil.copy2(file_path, backup)

        file_path.write_text(updated, encoding="utf-8")

    return True


def install_banner(project_root, home):
    """Copy the default banner and configure Bash startup."""

    source = project_root / "assets" / "banners" / "skull.txt"
    banner_dir = home / "tmx-toolkit-banners"
    destination = banner_dir / "skull.txt"

    if not source.is_file():
        print(f"Banner asset not found: {source}")
        return False

    banner_dir.mkdir(parents=True, exist_ok=True)

    shutil.copy2(source, destination)

    banner_code = f"""\
{BANNER_START}
if [[ $- == *i* && -t 1 && -z "${{TMX_BANNER_SHOWN:-}}" ]]; then
    TMX_BANNER_SHOWN=1
    TMX_BANNER_FILE="$HOME/tmx-toolkit-banners/skull.txt"

    if [[ -r "$TMX_BANNER_FILE" ]]; then
        printf '\\033[1;31m'
        cat "$TMX_BANNER_FILE"
        printf '\\033[0m\\n'
    fi
fi
{BANNER_END}
"""

    update_managed_block(
        home / ".bashrc",
        BANNER_START,
        BANNER_END,
        banner_code
    )

    print("Default skull banner installed successfully.")
    return True


def configure_termux_startup():
    """Install welcome message and default banner for Termux."""

    prefix = os.environ.get("PREFIX", "")

    is_termux = (
        bool(os.environ.get("TERMUX_VERSION"))
        or "com.termux" in prefix
    )

    if not is_termux:
        return

    home = Path.home()
    project_root = Path(__file__).resolve().parents[1]

    profile = home / ".bash_profile"

    startup_code = f"""\
{START_MARKER}
if [ -f "$HOME/.tmx-toolkit-name" ]; then
    name=$(cat "$HOME/.tmx-toolkit-name")
    printf '\\nWelcome back, %s!\\n\\n' "$name"
fi
{END_MARKER}
"""

    try:
        update_managed_block(
            profile,
            START_MARKER,
            END_MARKER,
            startup_code
        )

        print("TMX welcome configuration installed.")

        install_banner(project_root, home)

    except (OSError, RuntimeError) as error:
        print(f"Unable to configure Termux startup: {error}")

