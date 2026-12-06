import json
import os
import re
import shlex
import shutil
import tempfile
from pathlib import Path

from modules.quickflow.autocomplete import (
    install_autocomplete,
    remove_autocomplete,
)


BASHRC = Path.home() / ".bashrc"
CONFIG_DIR = Path.home() / ".config" / "tmx-toolkit"
COMMANDS_FILE = CONFIG_DIR / "quickflow.json"

START_MARKER = "# >>> TMX-QUICKFLOW START >>>"
END_MARKER = "# <<< TMX-QUICKFLOW END <<<"

CLI_MARKER = "# TMX-TOOLKIT QUICKFLOW CLI"


def load_commands():
    """Load user shortcuts from JSON storage."""

    if not COMMANDS_FILE.exists():
        return {}

    try:
        data = json.loads(COMMANDS_FILE.read_text(encoding="utf-8"))

        if not isinstance(data, dict):
            raise ValueError("Invalid command list format.")

        return data

    except (OSError, json.JSONDecodeError, ValueError) as error:
        raise RuntimeError(f"Cannot read saved commands: {error}")


def save_commands(commands):
    """Save shortcuts safely using atomic file replacement."""

    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=CONFIG_DIR,
            delete=False,
        ) as file:
            json.dump(commands, file, indent=4, ensure_ascii=False)
            file.write("\n")
            temp_path = Path(file.name)

        os.chmod(temp_path, 0o600)
        os.replace(temp_path, COMMANDS_FILE)

    except OSError:
        if temp_path and temp_path.exists():
            temp_path.unlink()
        raise


def validate_shortcut(shortcut):
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", shortcut):
        raise ValueError(
            "Shortcut must start with a letter or underscore "
            "and contain only letters, numbers or underscores."
        )


def validate_command(command):
    if not command or not command.strip():
        raise ValueError("Command cannot be empty.")

    if "\n" in command or "\r" in command:
        raise ValueError("Commands must be entered on a single line.")


def generate_block(commands):
    lines = [
        START_MARKER,
        "",
        "# TMX QuickFlow user shortcuts",
    ]

    for shortcut, command in commands.items():
        lines.append(f"alias {shortcut}={shlex.quote(command)}")

    lines.extend(["", END_MARKER])

    return "\n".join(lines)


def validate_block(content):
    starts = content.count(START_MARKER)
    ends = content.count(END_MARKER)

    if starts != ends or starts > 1:
        raise RuntimeError("Duplicate or incomplete QuickFlow markers.")

    if starts == 1:
        if content.index(START_MARKER) > content.index(END_MARKER):
            raise RuntimeError("Invalid QuickFlow marker order.")


def atomic_write(path, content, mode=0o644):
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


def update_shell_shortcuts(commands):
    """Update TMX shortcuts and autocomplete configuration."""

    content = (
        BASHRC.read_text(encoding="utf-8")
        if BASHRC.exists()
        else ""
    )

    validate_block(content)

    if commands:
        new_block = generate_block(commands)

        completion_line = (
            'if [ -f "$HOME/.config/tmx-toolkit/'
            'quickflow-completion.bash" ]; then\n'
            '    source "$HOME/.config/tmx-toolkit/'
            'quickflow-completion.bash"\n'
            'fi'
        )

        new_block += "\n" + completion_line

        if START_MARKER in content:
            start = content.index(START_MARKER)
            end = content.index(END_MARKER) + len(END_MARKER)
            updated = content[:start] + new_block + content[end:]
        else:
            updated = content
            if updated and not updated.endswith("\n"):
                updated += "\n"
            updated += "\n" + new_block + "\n"

    else:
        if START_MARKER not in content:
            updated = content
        else:
            start = content.index(START_MARKER)
            end = content.index(END_MARKER) + len(END_MARKER)
            updated = content[:start] + content[end:]

    if updated != content:
        backup = BASHRC.with_name(
            BASHRC.name + ".tmx-quickflow-backup"
        )

        if BASHRC.exists() and not backup.exists():
            shutil.copy2(BASHRC, backup)

        mode = BASHRC.stat().st_mode if BASHRC.exists() else 0o644
        atomic_write(BASHRC, updated, mode)

    if commands:
        install_autocomplete()
    else:
        remove_autocomplete()


def add_command(shortcut, command):
    commands = load_commands()

    validate_shortcut(shortcut)
    validate_command(command)

    if shortcut in commands:
        raise ValueError("This shortcut already exists.")

    commands[shortcut] = command
    save_commands(commands)
    update_shell_shortcuts(commands)

    print(f"Shortcut '{shortcut}' added successfully.")
    print("Run: source ~/.bashrc")


def edit_command(old_shortcut, new_shortcut, new_command):
    commands = load_commands()

    if old_shortcut not in commands:
        raise ValueError("Selected shortcut does not exist.")

    validate_shortcut(new_shortcut)
    validate_command(new_command)

    if new_shortcut != old_shortcut and new_shortcut in commands:
        raise ValueError("That shortcut name is already in use.")

    updated = {}

    for shortcut, command in commands.items():
        if shortcut == old_shortcut:
            updated[new_shortcut] = new_command
        else:
            updated[shortcut] = command

    save_commands(updated)
    update_shell_shortcuts(updated)

    print(f"Shortcut '{new_shortcut}' updated successfully.")
    print("Run: source ~/.bashrc")


def delete_command(shortcut):
    commands = load_commands()

    if shortcut not in commands:
        raise ValueError("Selected shortcut does not exist.")

    del commands[shortcut]

    save_commands(commands)
    update_shell_shortcuts(commands)

    print(f"Shortcut '{shortcut}' deleted successfully.")
    print("Run: source ~/.bashrc")


def list_commands():
    commands = load_commands()

    print("\n╔══════════════════════════════════════════╗")
    print("║            TMX QUICKFLOW                 ║")
    print("║           YOUR COMMANDS                  ║")
    print("╠══════════════════════════════════════════╣")

    if not commands:
        print("║          No commands added yet!          ║")
    else:
        for number, (shortcut, command) in enumerate(
            commands.items(), start=1
        ):
            print(f"║ [{number}] {shortcut:<10} → {command[:24]:<24} ║")

    print("╚══════════════════════════════════════════╝")


def install_cli():
    """Install the unified TMX-Toolkit launcher."""

    prefix = os.environ.get("PREFIX")

    if not prefix:
        raise RuntimeError("Termux PREFIX environment variable not found.")

    project = Path(__file__).resolve().parents[2]
    cli_file = project / "modules" / "quickflow" / "cli.py"
    main_file = project / "main.py"
    cli_path = Path(prefix) / "bin" / "tmx"

    if not cli_file.is_file() or not main_file.is_file():
        raise RuntimeError("TMX-Toolkit project files not found.")

    if cli_path.exists():
        try:
            existing = cli_path.read_text(
                encoding="utf-8",
                errors="replace"
            )
        except OSError as error:
            raise RuntimeError(
                f"Cannot inspect existing tmx command: {error}"
            )

        if CLI_MARKER not in existing:
            raise RuntimeError(
                "Existing tmx command is not TMX-managed. "
                "It will not be overwritten."
            )

    wrapper = f"""#!/data/data/com.termux/files/usr/bin/sh
{CLI_MARKER}
TMX_PROJECT={shlex.quote(str(project))}

if [ ! -f "$TMX_PROJECT/main.py" ]; then
    echo "TMX-Toolkit installation not found." >&2
    exit 1
fi

export PYTHONPATH="$TMX_PROJECT${{PYTHONPATH:+:$PYTHONPATH}}"
cd "$TMX_PROJECT" || exit 1
exec python -m modules.quickflow.cli "$@"
"""

    atomic_write(cli_path, wrapper, 0o755)

    print(f"TMX launcher installed: {cli_path}")
    print(f"Project location: {project}")

def remove_cli():
    prefix = os.environ.get("PREFIX")

    if not prefix:
        raise RuntimeError("Termux PREFIX environment variable not found.")

    cli_path = Path(prefix) / "bin" / "tmx"

    if not cli_path.exists():
        return

    content = cli_path.read_text(
        encoding="utf-8",
        errors="replace"
    )

    if CLI_MARKER not in content:
        raise RuntimeError("Refusing to remove a command not managed by TMX.")

    cli_path.unlink()


def reset_shortcuts():
    update_shell_shortcuts({})
    save_commands({})

    print("QuickFlow reset completed.")
    print("Saved shortcuts and TMX shell aliases were removed.")
    print("The main TMX launcher was preserved.")
    print("Other shell configurations were preserved.")


def apply_shortcuts():
    """Compatibility function for the previous QuickFlow version."""

    commands = load_commands()
    update_shell_shortcuts(commands)
    install_cli()

    print("QuickFlow configuration applied.")

