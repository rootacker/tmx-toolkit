import json
import shlex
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


# ==========================================
# CONFIGURATION MANAGEMENT
# ==========================================

def load_config():
    """Load saved settings or return defaults."""

    if not CONFIG_FILE.exists():
        return DEFAULT_CONFIG.copy()

    try:
        with CONFIG_FILE.open("r", encoding="utf-8") as file:
            saved = json.load(file)

        if not isinstance(saved, dict):
            return DEFAULT_CONFIG.copy()

        config = DEFAULT_CONFIG.copy()

        for key in config:
            if key in saved:
                config[key] = saved[key]

        return config

    except (OSError, json.JSONDecodeError):
        print("Configuration error. Using default settings.")
        return DEFAULT_CONFIG.copy()


def save_config(config):
    """Save settings and regenerate Bash prompt configuration."""

    try:
        CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)

        with CONFIG_FILE.open("w", encoding="utf-8") as file:
            json.dump(config, file, indent=4, ensure_ascii=False)

        generate_shell_config(config)

        print("\nSettings saved successfully!")
        print("Restart Termux or reload .bashrc to apply.")
        return True

    except OSError as error:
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
# BASH CONFIGURATION GENERATOR
# ==========================================

def generate_shell_config(config):
    """Generate a safe Bash configuration file."""

    username = str(config["username"])
    hostname = str(config["hostname"])
    symbol = str(config["symbol"])
    line_symbol = str(config["line_symbol"])

    primary = COLORS.get(config["primary_color"], "36")
    user_color = COLORS.get(config["username_color"], "32")
    path_color = COLORS.get(config["path_color"], "33")

    line_length = max(1, min(int(config["line_length"]), 30))
    line = line_symbol * line_length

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

    content = "PS1=" + shlex.quote(prompt) + "\n"

    SHELL_CONFIG.write_text(content, encoding="utf-8")


# ==========================================
# INPUT HELPERS
# ==========================================

def get_text(prompt, current):
    """Get non-empty text from user."""

    value = input(f"{prompt} [{current}]: ").strip()

    return value if value else current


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
        config["username"]
    )


def change_hostname(config):
    config["hostname"] = get_text(
        "Enter hostname",
        config["hostname"]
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
    symbol = input("Enter connector line character [━]: ").strip()

    if symbol:
        config["line_symbol"] = symbol[0]

    length = input("Enter line length [7]: ").strip()

    if length.isdigit():
        config["line_length"] = max(1, min(int(length), 30))


# ==========================================
# PREVIEW
# ==========================================

def preview(config):
    """Display a colored prompt preview."""

    primary = COLORS.get(config["primary_color"], "36")
    user = COLORS.get(config["username_color"], "32")
    path = COLORS.get(config["path_color"], "33")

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
    """Restore default configuration."""

    confirm = input(
        "Reset all prompt settings? (y/n): "
    ).strip().lower()

    if confirm == "y":
        save_config(DEFAULT_CONFIG.copy())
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

