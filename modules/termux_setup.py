import os
import shutil
from pathlib import Path


START_MARKER = "# >>> TMX-TOOLKIT START >>>"
END_MARKER = "# <<< TMX-TOOLKIT END <<<"


def configure_termux_startup():
    """Install or migrate the personalized Termux welcome configuration."""

    prefix = os.environ.get("PREFIX", "")
    is_termux = (
        bool(os.environ.get("TERMUX_VERSION"))
        or "com.termux" in prefix
    )

    if not is_termux:
        return

    profile = Path.home() / ".bash_profile"

    startup_code = f"""\
{START_MARKER}
if [ -f "$HOME/.tmx-toolkit-name" ]; then
    name=$(cat "$HOME/.tmx-toolkit-name")
    printf '\\nWelcome back, %s!\\n\\n' "$name"
fi
{END_MARKER}
"""

    try:
        content = (
            profile.read_text(encoding="utf-8")
            if profile.exists()
            else ""
        )

        # Check whether configuration is already managed.
        if START_MARKER in content or END_MARKER in content:
            print("TMX startup configuration already exists.")
            return

        # Find the old manually configured welcome block.
        lines = content.splitlines(keepends=True)
        legacy_start = 'if [ -f "$HOME/.tmx-toolkit-name" ]; then'

        matches = []

        for index, line in enumerate(lines):
            if line.strip() != legacy_start:
                continue

            for end_index in range(index + 1, len(lines)):
                if lines[end_index].strip() == "fi":
                    block = "".join(lines[index:end_index + 1])

                    if (
                        "name=$(cat" in block
                        and "Welcome back, %s!" in block
                    ):
                        matches.append((index, end_index))
                    break

        if len(matches) > 1:
            print("Multiple legacy blocks found. Manual review required.")
            return

        if len(matches) == 1:
            start, end = matches[0]

            backup = profile.with_name(
                profile.name + ".tmx-backup"
            )

            if backup.exists():
                print("Backup already exists. Migration cancelled.")
                return

            # Back up the original file before modifying it.
            shutil.copy2(profile, backup)

            # Replace only the old TMX welcome block.
            lines[start:end + 1] = [startup_code]

            profile.write_text(
                "".join(lines),
                encoding="utf-8"
            )

            print("Existing welcome configuration migrated.")
            print(f"Backup created: {backup}")
            return

        # Add configuration if no old block exists.
        with profile.open("a", encoding="utf-8") as file:
            if content and not content.endswith("\n"):
                file.write("\n")

            file.write(startup_code)

        print("TMX startup configuration installed successfully.")

    except OSError as error:
        print(f"Unable to configure Termux startup: {error}")

