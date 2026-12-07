
import json
import os
import shlex
import tempfile
from pathlib import Path


# ==========================================
# CONFIGURATION
# ==========================================

CONFIG_FILE = Path.home() / ".tmx-toolkit-prompt.json"
SHELL_CONFIG = Path.home() / ".tmx-toolkit-prompt.sh"

DEFAULT_CONFIG = {
    "username": "rootacker",
    "hostname": "termux",
    "symbol": "➤",
    "line_symbol": "━",
    "line_length": 7,
    "primary_color": "cyan",
    "username_color": "green",
    "path_color": "yellow",
    "theme": "hacker"
}

COLORS = {
    "cyan": "36",
    "green": "32",
    "yellow": "33",
    "red": "31",
    "blue": "34",
    "magenta": "35",
    "white": "37"
}

SYMBOLS = ["➤", "➜", "»", "⚡", "❯", "▶"]

TEXT_LIMITS = {
    "username": 32,
    "hostname": 32,
    "symbol": 8,
    "line_symbol": 1
}


# ==========================================
# VALIDATION
# ==========================================

def valid_text(value, field):
    """Validate user-controlled prompt text."""

    if not isinstance(value, str):
        return False

    value = value.strip()

    if not value or len(value) > TEXT_LIMITS[field]:
        return False

    if not value.isprintable():
        return False

    return True


def validate_config(config):
    """Validate and normalize configuration."""

    if not isinstance(config, dict):
        return DEFAULT_CONFIG.copy()

    clean = DEFAULT_CONFIG.copy()

    for field in ("username", "hostname", "symbol", "line_symbol"):
        value = config.get(field)

        if valid_text(value, field):
            clean[field] = value.strip()

    for field in ("primary_color", "username_color", "path_color"):
        value = config.get(field)

        if isinstance(value, str) and value in COLORS:
            clean[field] = value

    length = config.get("line_length")

    if isinstance(length, int) and not isinstance(length, bool):
        clean["line_length"] = max(1, min(length, 30))

    theme = config.get("theme")

    if (
        isinstance(theme, str)
        and theme.isprintable()
        and len(theme) <= 32
    ):
        clean["theme"] = theme

    return clean


# ==========================================
# SAFE FILE WRITING
# ==========================================

def atomic_write(file_path, content):
    """Write files safely using atomic replacement."""

    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)

    temp_path = None
    old_mode = None

    if file_path.exists():
        old_mode = file_path.stat().st_mode & 0o777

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


# ==========================================
# BASH CONFIGURATION GENERATOR
# ==========================================

def generate_shell_config(config):
    """Generate a sourceable Bash prompt configuration."""

    config = validate_config(config)

    username = config["username"]
    hostname = config["hostname"]
    symbol = config["symbol"]
    line_symbol = config["line_symbol"]

    primary = COLORS[config["primary_color"]]
    user_color = COLORS[config["username_color"]]
    path_color = COLORS[config["path_color"]]

    line = line_symbol * config["line_length"]

    prompt = (
        f"\\n\\[\\e[1;{primary}m\\]"
        f"┌── ( "
        f"\\[\\e[1;{user_color}m\\]{username}"
        f"\\[\\e[1;{primary}m\\] ㉿ {hostname} "
        f") ——{symbol} "
        f"\\[\\e[1;{path_color}m\\]\\w"
        f"\\[\\e[1;{primary}m\\]\\n│\\n"
        f"└{line}{symbol} "
        f"\\[\\e[0m\\]"
    )

    return "PS1=" + shlex.quote(prompt) + "\n"


def ensure_shell_config(config):
    """Ensure the generated Bash prompt file exists and is current."""

    try:
        expected = generate_shell_config(config)

        if SHELL_CONFIG.exists():
            current = SHELL_CONFIG.read_text(encoding="utf-8")

            if current == expected:
                return True

        atomic_write(SHELL_CONFIG, expected)
        return True

    except (OSError, ValueError) as error:
        print(f"Unable to generate prompt file: {error}")
        return False


# ==========================================
# CONFIGURATION MANAGEMENT
# ==========================================

def load_config():
    """Load saved settings and ensure Bash configuration exists."""

    if not CONFIG_FILE.exists():
        config = DEFAULT_CONFIG.copy()
        ensure_shell_config(config)
        return config

    try:
        with CONFIG_FILE.open("r", encoding="utf-8") as file:
            saved = json.load(file)

        config = validate_config(saved)

        if config != saved:
            print("Some invalid settings were corrected.")

        ensure_shell_config(config)

        return config

    except (OSError, json.JSONDecodeError):
        print("Configuration error. Using default settings.")

        config = DEFAULT_CONFIG.copy()
        ensure_shell_config(config)

        return config


def save_config(config):
    """Save JSON settings and generate the Bash prompt file."""

    config = validate_config(config)

    try:
        json_content = json.dumps(
            config,
            indent=4,
            ensure_ascii=False
        )

        shell_content = generate_shell_config(config)

        atomic_write(CONFIG_FILE, json_content + "\n")
        atomic_write(SHELL_CONFIG, shell_content)

        print("\nSettings saved successfully!")
        print(f"JSON: {CONFIG_FILE}")
        print(f"Bash prompt: {SHELL_CONFIG}")
        print("\nRestart Termux to apply the saved prompt.")
        print("For immediate application, run:")
        print("source ~/.tmx-toolkit-prompt.sh")

        return True

    except (OSError, ValueError) as error:
        print(f"Unable to save settings: {error}")
        return False


def update_config(key, value):
    """Update one configuration setting."""

    if key not in DEFAULT_CONFIG:
        print("Invalid configuration option.")
        return False

    config = load_config()
    config[key] = value

    return save_config(config)


# ==========================================
# INPUT HELPERS
# ==========================================

def get_text(prompt, current, field):
    """Get validated text from user."""

    value = input(f"{prompt} [{current}]: ").strip()

    if not value:
        return current

    if not valid_text(value, field):
        print(
            "Invalid input. Empty, oversized or "
            "control characters are not allowed."
        )
        return current

    return value


def select_color(title, current):
    """Display color selection menu."""

    options = list(COLORS.keys())

    print(f"\n{title}")

    for index, color in enumerate(options, 1):
        print(f"{index}. {color.title()}")

    print(f"Current: {current}")

    choice = input("Choose color number: ").strip()

    if not choice:
        return current

    if choice.isdigit() and 1 <= int(choice) <= len(options):
        return options[int(choice) - 1]

    print("Invalid color selection.")
    return current


# ==========================================
# CUSTOMIZATION FUNCTIONS
# ==========================================

def change_username(config):
    config["username"] = get_text(
        "Enter username",
        config["username"],
        "username"
    )


def change_hostname(config):
    config["hostname"] = get_text(
        "Enter hostname",
        config["hostname"],
        "hostname"
    )


def change_symbol(config):
    print("\nAvailable prompt symbols:")

    for index, symbol in enumerate(SYMBOLS, 1):
        print(f"{index}. {symbol}")

    choice = input("Choose symbol: ").strip()

    if choice.isdigit() and 1 <= int(choice) <= len(SYMBOLS):
        config["symbol"] = SYMBOLS[int(choice) - 1]
    else:
        print("Invalid symbol selection.")


def change_colors(config):
    config["primary_color"] = select_color(
        "Primary color",
        config["primary_color"]
    )

    config["username_color"] = select_color(
        "Username color",
        config["username_color"]
    )

    config["path_color"] = select_color(
        "Directory color",
        config["path_color"]
    )


def change_line(config):
    symbol = input(
        "Enter connector line character [━]: "
    ).strip()

    if symbol:
        if valid_text(symbol, "line_symbol"):
            config["line_symbol"] = symbol
        else:
            print("Enter exactly one printable character.")

    length = input("Enter line length [7]: ").strip()

    if not length:
        return

    if length.isdigit():
        number = int(length)

        if 1 <= number <= 30:
            config["line_length"] = number
        else:
            print("Line length must be between 1 and 30.")
    else:
        print("Invalid line length.")


# ==========================================
# PREVIEW
# ==========================================

def preview(config):
    """Display a colored prompt preview."""

    config = validate_config(config)

    primary = COLORS[config["primary_color"]]
    user = COLORS[config["username_color"]]
    path = COLORS[config["path_color"]]

    cyan = f"\033[1;{primary}m"
    green = f"\033[1;{user}m"
    yellow = f"\033[1;{path}m"
    reset = "\033[0m"

    line = config["line_symbol"] * config["line_length"]

    print("\n")

    print(
        f"{cyan}┌── ( {green}{config['username']}"
        f"{cyan} ㉿ {config['hostname']} ) "
        f"——{config['symbol']} "
        f"{yellow}~/tmx-toolkit{reset}"
    )

    print(f"{cyan}│")
    print(f"└{line}{config['symbol']}{reset}")
    print()


# ==========================================
# RESET SETTINGS
# ==========================================

def reset_config():
    """Restore default prompt configuration."""

    confirm = input(
        "Reset all prompt settings? (y/n): "
    ).strip().lower()

    if confirm == "y":
        if save_config(DEFAULT_CONFIG.copy()):
            print("Prompt settings restored to defaults.")
    else:
        print("Reset cancelled.")


# ==========================================
# MAIN MENU
# ==========================================

def main():
    """Run prompt customization menu."""

    config = load_config()

    while True:
        print("\n")
        print("╔════════════════════════════════╗")
        print("║       TMX PROMPT CUSTOMIZER    ║")
        print("╠════════════════════════════════╣")
        print("║ 1. Change Username             ║")
        print("║ 2. Change Hostname             ║")
        print("║ 3. Change Prompt Symbol        ║")
        print("║ 4. Change Colors               ║")
        print("║ 5. Change Connector Line       ║")
        print("║ 6. Preview Design              ║")
        print("║ 7. Save Settings               ║")
        print("║ 8. Reset Defaults              ║")
        print("║ 9. Back                        ║")
        print("╚════════════════════════════════╝")

        choice = input("\nChoose an option: ").strip()

        if choice == "1":
            change_username(config)

        elif choice == "2":
            change_hostname(config)

        elif choice == "3":
            change_symbol(config)

        elif choice == "4":
            change_colors(config)

        elif choice == "5":
            change_line(config)

        elif choice == "6":
            preview(config)

        elif choice == "7":
            save_config(config)

        elif choice == "8":
            reset_config()
            config = load_config()

        elif choice == "9":
            print("Returning to main menu.")
            break

        else:
            print("Invalid option.")


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()

