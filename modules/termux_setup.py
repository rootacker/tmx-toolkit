import os
import shutil
import tempfile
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

    if code.count(start_marker) != 1 or code.count(end_marker) != 1:
        raise RuntimeError("New configuration has invalid markers.")

    if code.index(start_marker) > code.index(end_marker):
        raise RuntimeError("START marker must appear before END marker.")

    if start_count == 1:
        start = content.index(start_marker)
        end = content.index(end_marker)

        if end < start:
            raise RuntimeError(
                f"END marker appears before START marker in {file_path}"
            )

        end += len(end_marker)

        updated = content[:start] + code.rstrip() + content[end:]

    else:
        updated = content

        if updated and not updated.endswith("\n"):
            updated += "\n"

        updated += "\n" + code.rstrip() + "\n"

    if updated == content:
        return True

    backup = file_path.with_name(
        file_path.name + ".tmx-backup"
    )

    file_path.parent.mkdir(parents=True, exist_ok=True)

    if file_path.exists() and not backup.exists():
        shutil.copy2(file_path, backup)

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=file_path.parent,
            delete=False
        ) as temp_file:
            temp_file.write(updated)
            temp_path = Path(temp_file.name)

        if file_path.exists():
            os.chmod(temp_path, file_path.stat().st_mode)

        os.replace(temp_path, file_path)

    except OSError:
        if temp_path and temp_path.exists():
            temp_path.unlink()
        raise

    return True


def install_banner(project_root, home):
    """Install the default banner without overwriting user changes."""

    source = project_root / "assets" / "banners" / "skull.txt"
    banner_dir = home / "tmx-toolkit-banners"
    destination = banner_dir / "skull.txt"

    if not source.is_file():
        print(f"Banner asset not found: {source}")
        return False

    banner_dir.mkdir(parents=True, exist_ok=True)

    if not destination.exists():
        shutil.copy2(source, destination)
        print("Default skull banner copied.")
    else:
        print("Existing personal skull banner preserved.")

    original_skull = banner_dir / "skull-original.txt"

    if not original_skull.exists():
        shutil.copy2(source, original_skull)
        print("Original skull source installed.")
    else:
        print("Existing original skull source preserved.")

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

    print("Skull banner startup configuration installed.")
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

