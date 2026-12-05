from pathlib import Path
import json

try:
    from pyfiglet import Figlet
    PYFIGLET_AVAILABLE = True
except ImportError:
    PYFIGLET_AVAILABLE = False


# ==========================================
# CONFIGURATION
# ==========================================

OUTPUT_DIR = Path.home() / "tmx-toolkit-banners"
PROJECT_ROOT = Path(__file__).resolve().parents[2]
SKULL_FILE = PROJECT_ROOT / "assets" / "banners" / "skull.txt"

RESET = "\033[0m"

COLORS = {
    "1": ("\033[1;31m", "Red"),
    "2": ("\033[1;36m", "Cyan"),
    "3": ("\033[1;32m", "Green"),
    "4": ("\033[1;33m", "Yellow"),
    "5": ("\033[1;35m", "Magenta"),
    "6": ("\033[1;34m", "Blue"),
    "7": ("\033[1;37m", "White"),
}

DEFAULT_WIDTH = 49
MIN_WIDTH = 15
MAX_WIDTH = 200


# ==========================================
# COLOR MANAGEMENT
# ==========================================

def choose_color(default="2"):
    if default not in COLORS:
        default = "2"

    print("\nChoose color:")

    for key, (_, name) in COLORS.items():
        print(f"{key}. {name}")

    choice = input(
        f"Color [{COLORS[default][1]}]: "
    ).strip()

    if not choice:
        choice = default

    if choice not in COLORS:
        print("Invalid choice. Using saved/default color.")
        choice = default

    return choice


def get_metadata_path(file_path):
    return file_path.with_suffix(".json")


def load_saved_color(file_path):
    metadata_path = get_metadata_path(file_path)

    if not metadata_path.exists():
        return "2"

    try:
        metadata = json.loads(
            metadata_path.read_text(encoding="utf-8")
        )

        color = metadata.get("color", "2")

        return color if color in COLORS else "2"

    except (OSError, json.JSONDecodeError, AttributeError):
        return "2"


# ==========================================
# SIZE MANAGEMENT
# ==========================================

def get_width(original_width):
    print(f"\nOriginal width: {original_width} columns")
    print(f"Current default width: {DEFAULT_WIDTH}")

    choice = input(
        "Custom width (Enter = default): "
    ).strip()

    if not choice:
        return DEFAULT_WIDTH

    try:
        width = int(choice)

        if MIN_WIDTH <= width <= MAX_WIDTH:
            return width

        print(
            f"Choose between {MIN_WIDTH} and {MAX_WIDTH}."
        )

    except ValueError:
        print("Invalid width. Using default.")

    return DEFAULT_WIDTH


def resize_art(lines, target_width):
    """Resize ASCII artwork while preserving proportions."""

    lines = [line.rstrip("\n") for line in lines]

    while lines and not lines[0].strip():
        lines.pop(0)

    while lines and not lines[-1].strip():
        lines.pop()

    if not lines:
        return ""

    source_width = max(len(line) for line in lines)
    source_height = len(lines)

    if source_width == 0:
        return ""

    target_height = max(
        1,
        round(source_height * target_width / source_width)
    )

    result = []

    for y in range(target_height):
        source_y = min(
            source_height - 1,
            int(y * source_height / target_height)
        )

        row = lines[source_y].ljust(source_width)
        output_row = []

        for x in range(target_width):
            source_x = min(
                source_width - 1,
                int(x * source_width / target_width)
            )

            output_row.append(row[source_x])

        result.append("".join(output_row).rstrip())

    return "\n".join(result) + "\n"


# ==========================================
# DISPLAY AND SAVE
# ==========================================

def display_art(content, title="Banner", saved_color="2"):
    lines = content.splitlines()

    original_width = max(
        (len(line) for line in lines),
        default=DEFAULT_WIDTH
    )

    width = get_width(original_width)
    resized = resize_art(lines, width)

    color_key = choose_color(saved_color)
    color_code = COLORS[color_key][0]

    print(f"\n{color_code}{resized}{RESET}")

    if input(
        "Save this version? (y/n): "
    ).strip().lower() == "y":

        save_banner(resized, color_key)


def save_banner(content, color_key):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    filename = input(
        "Filename (without extension): "
    ).strip()

    safe_name = "".join(
        char for char in filename
        if char.isalnum() or char in "-_"
    )

    if not safe_name:
        safe_name = "tmx-banner"

    file_path = OUTPUT_DIR / f"{safe_name}.txt"
    metadata_path = get_metadata_path(file_path)

    if file_path.exists():
        overwrite = input(
            "File exists. Overwrite? (y/n): "
        ).strip().lower()

        if overwrite != "y":
            print("Save cancelled.")
            return

    try:
        metadata = {
            "color": color_key,
            "color_name": COLORS[color_key][1]
        }

        # Save artwork and its color metadata.
        file_path.write_text(content, encoding="utf-8")

        metadata_path.write_text(
            json.dumps(metadata, indent=4),
            encoding="utf-8"
        )

        print(f"Saved successfully: {file_path}")
        print(f"Saved color: {COLORS[color_key][1]}")

    except OSError as error:
        print(f"Save failed: {error}")


# ==========================================
# TEXT BANNER
# ==========================================

def make_banner(text, font):
    if PYFIGLET_AVAILABLE:
        try:
            return Figlet(font=font).renderText(text)
        except Exception:
            pass

    border = "=" * (len(text) + 8)

    return (
        f"{border}\n"
        f"=== {text.upper()} ===\n"
        f"{border}\n"
    )


def choose_font():
    fonts = [
        "standard",
        "slant",
        "small",
        "block",
        "banner3-D",
        "doom",
        "digital"
    ]

    if not PYFIGLET_AVAILABLE:
        print("pyfiglet unavailable. Using fallback font.")
        return "standard"

    print("\nAvailable fonts:")

    for index, font in enumerate(fonts, 1):
        print(f"{index}. {font}")

    choice = input("Choose font [1]: ").strip() or "1"

    if choice.isdigit() and 1 <= int(choice) <= len(fonts):
        return fonts[int(choice) - 1]

    print("Invalid choice. Using standard.")
    return "standard"


def create_text_banner():
    text = input("\nEnter banner text: ").strip()

    if not text:
        print("Text cannot be empty.")
        return

    if len(text) > 40:
        print("Maximum 40 characters allowed.")
        return

    font = choose_font()
    banner = make_banner(text, font)

    display_art(banner, "Text Banner")


# ==========================================
# PREMIUM SKULL
# ==========================================

def show_skull():
    if not SKULL_FILE.is_file():
        print("\nDefault skull design not found.")
        print(f"Expected: {SKULL_FILE}")
        return

    try:
        skull = SKULL_FILE.read_text(encoding="utf-8")
        display_art(skull, "Premium Skull")

    except OSError as error:
        print(f"Unable to load skull: {error}")


# ==========================================
# DELETE BANNER
# ==========================================

def delete_banner(files):
    if not files:
        print("\nNo banners available to delete.")
        return

    print("\n========== DELETE BANNER ==========")

    for index, file in enumerate(files, 1):
        print(f"{index}. {file.stem}")

    choice = input(
        "\nEnter banner number to delete (0 = Cancel): "
    ).strip()

    if choice == "0":
        print("Delete cancelled.")
        return

    if not choice.isdigit():
        print("Invalid selection.")
        return

    index = int(choice) - 1

    if not 0 <= index < len(files):
        print("Invalid selection.")
        return

    selected_file = files[index]
    metadata_file = get_metadata_path(selected_file)

    confirm = input(
        f"Delete '{selected_file.stem}' permanently? (y/n): "
    ).strip().lower()

    if confirm != "y":
        print("Delete cancelled.")
        return

    try:
        selected_file.unlink()

        if metadata_file.exists():
            metadata_file.unlink()

        print(f"Deleted successfully: {selected_file.stem}")

    except OSError as error:
        print(f"Delete failed: {error}")


# ==========================================
# SAVED BANNERS GALLERY
# ==========================================

def saved_banners_gallery():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    while True:

        # Refresh list after every operation.
        files = sorted(OUTPUT_DIR.glob("*.txt"))

        print("\n========== SAVED BANNERS ==========")

        if not files:
            print("No saved banners found.")
        else:
            for index, file in enumerate(files, 1):
                saved_color = load_saved_color(file)
                color_name = COLORS[saved_color][1]

                print(
                    f"{index}. {file.stem} [{color_name}]"
                )

        print("\nD. Delete a banner")
        print("0. Back")

        choice = input(
            "\nSelect an option: "
        ).strip().lower()

        if choice == "0":
            return

        elif choice == "d":
            delete_banner(files)
            continue

        if not choice.isdigit():
            print("Invalid selection.")
            continue

        index = int(choice) - 1

        if not 0 <= index < len(files):
            print("Invalid selection.")
            continue

        selected_file = files[index]

        try:
            content = selected_file.read_text(
                encoding="utf-8"
            )

            saved_color = load_saved_color(selected_file)

            display_art(
                content,
                selected_file.stem,
                saved_color
            )

        except OSError as error:
            print(f"Unable to open banner: {error}")


# ==========================================
# SIZE SETTINGS
# ==========================================

def size_settings():
    global DEFAULT_WIDTH

    print("\n========== SIZE SETTINGS ==========")
    print(f"Current default width: {DEFAULT_WIDTH}")
    print(f"Minimum width: {MIN_WIDTH}")
    print(f"Maximum width: {MAX_WIDTH}")

    choice = input(
        "Enter new default width: "
    ).strip()

    try:
        width = int(choice)

        if MIN_WIDTH <= width <= MAX_WIDTH:
            DEFAULT_WIDTH = width
            print(
                f"Default width changed to {width} columns."
            )
        else:
            print("Width is outside the allowed range.")

    except ValueError:
        print("Invalid width.")


# ==========================================
# MAIN MENU
# ==========================================

def main():
    while True:
        print("\n╔════════════════════════════════╗")
        print("║       TMX BANNER GENERATOR     ║")
        print("╠════════════════════════════════╣")
        print("║ 1. Create Text Banner          ║")
        print("║ 2. Premium Skull Art           ║")
        print("║ 3. Saved Banners Gallery       ║")
        print("║ 4. Banner Size Settings        ║")
        print("║ 5. Back                        ║")
        print("╚════════════════════════════════╝")

        choice = input(
            "\nChoose an option: "
        ).strip()

        if choice == "1":
            create_text_banner()

        elif choice == "2":
            show_skull()

        elif choice == "3":
            saved_banners_gallery()

        elif choice == "4":
            size_settings()

        elif choice == "5":
            break

        else:
            print("Invalid option.")


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()

