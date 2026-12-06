import os
import shutil
import tempfile
from pathlib import Path

try:
    import pyfiglet
except ImportError:
    pyfiglet = None


PROJECT_ROOT = Path(__file__).resolve().parents[2]

BANNER_DIR = Path.home() / "tmx-toolkit-banners"
OUTPUT_FILE = BANNER_DIR / "skull.txt"

PREMIUM_SKULL = PROJECT_ROOT / "assets" / "banners" / "skull.txt"
ORIGINAL_SKULL = BANNER_DIR / "skull-original.txt"

RED = "\033[1;31m"
RESET = "\033[0m"


def terminal_width():
    return shutil.get_terminal_size((80, 24)).columns


def resize_art(content, width):
    lines = content.splitlines()

    if not lines:
        return ""

    source_width = max(len(line) for line in lines)

    if source_width <= width:
        return "\n".join(lines)

    ratio = width / source_width
    target_height = max(1, round(len(lines) * ratio))

    result = []

    for y in range(target_height):
        source_y = min(int(y / ratio), len(lines) - 1)
        line = lines[source_y]
        result.append(line[:width])

    return "\n".join(result)


def display_art(content):
    width = max(20, terminal_width() - 2)
    content = resize_art(content, width)

    print("\n")
    print(RED + content + RESET)
    print("\n")


def save_banner(content):
    BANNER_DIR.mkdir(parents=True, exist_ok=True)

    fd, temp_path = tempfile.mkstemp(
        prefix=".banner_",
        suffix=".tmp",
        dir=BANNER_DIR
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            file.write(content.rstrip() + "\n")

        os.replace(temp_path, OUTPUT_FILE)

        print("\nBanner saved successfully!")
        print(f"File: {OUTPUT_FILE}")

    except Exception:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        raise


def ask_to_save(content):
    while True:
        choice = input("Save this banner? (y/n): ").strip().lower()

        if choice == "y":
            try:
                save_banner(content)
            except OSError as error:
                print(f"Could not save banner: {error}")
            return

        if choice == "n":
            print("Banner not saved.")
            return

        print("Please enter y or n.")


def create_text_banner():
    text = input("\nEnter your banner text: ").strip()

    if not text:
        print("Text cannot be empty.")
        return

    if pyfiglet:
        try:
            content = pyfiglet.figlet_format(text, font="standard")
        except Exception:
            content = text
    else:
        content = text

    display_art(content)
    ask_to_save(content)


def show_premium_skull():
    if not PREMIUM_SKULL.is_file():
        print(f"\nPremium skull not found:\n{PREMIUM_SKULL}")
        return

    content = PREMIUM_SKULL.read_text(encoding="utf-8")

    if not content.strip():
        print("Premium skull file is empty.")
        return

    display_art(content)
    ask_to_save(content)


def generate_compact_skull(target_width):
    if not ORIGINAL_SKULL.is_file():
        raise FileNotFoundError(
            f"Original skull not found: {ORIGINAL_SKULL}"
        )

    lines = ORIGINAL_SKULL.read_text(
        encoding="utf-8"
    ).splitlines()

    lines = [line for line in lines if line.strip()]

    if not lines:
        raise ValueError("Original skull file is empty.")

    ramp = " .:-=+*#%@"

    def density(char):
        if char in ramp:
            return ramp.index(char) / (len(ramp) - 1)
        return 0.0

    source_width = max(len(line) for line in lines)
    source_height = len(lines)

    target_height = max(
        1,
        round(source_height * target_width / source_width)
    )

    result = []

    for y in range(target_height):
        y_start = int(y * source_height / target_height)
        y_end = max(
            y_start + 1,
            int((y + 1) * source_height / target_height)
        )

        output_line = []

        for x in range(target_width):
            x_start = int(x * source_width / target_width)
            x_end = max(
                x_start + 1,
                int((x + 1) * source_width / target_width)
            )

            values = []

            for sy in range(y_start, min(y_end, source_height)):
                row = lines[sy].ljust(source_width)

                for sx in range(x_start, min(x_end, source_width)):
                    values.append(density(row[sx]))

            average = sum(values) / len(values) if values else 0
            index = round(average * (len(ramp) - 1))

            output_line.append(ramp[index])

        result.append("".join(output_line).rstrip())

    return "\n".join(result)


def show_compact_skull():
    try:
        width = max(20, terminal_width() - 2)
        content = generate_compact_skull(width)

        display_art(content)
        ask_to_save(content)

    except (OSError, ValueError) as error:
        print(f"\nCould not generate compact skull: {error}")


def main():
    while True:
        print(RED + "\n========== BANNER GENERATOR ==========" + RESET)
        print("1. Create Text Banner")
        print("2. Premium Skull Art")
        print("3. Compact Skull Art")
        print("4. Back")
        print(RED + "======================================" + RESET)

        choice = input("\nChoose an option: ").strip()

        if choice == "1":
            create_text_banner()

        elif choice == "2":
            show_premium_skull()

        elif choice == "3":
            show_compact_skull()

        elif choice == "4":
            break

        else:
            print("Invalid option. Choose 1, 2, 3 or 4.")


if __name__ == "__main__":
    main()

