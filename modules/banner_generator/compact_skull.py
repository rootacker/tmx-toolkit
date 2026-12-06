from pathlib import Path

SOURCE = Path.home() / "tmx-toolkit-banners" / "skull-original.txt"

DEFAULT_WIDTH = 49
MIN_WIDTH = 15
MAX_WIDTH = 200

RAMP = " .:-=+*#%@"


def density(char):
    if char in RAMP:
        return RAMP.index(char) / (len(RAMP) - 1)

    return 0.0


def resize_ascii(lines, target_width=DEFAULT_WIDTH):
    if (
        not isinstance(target_width, int)
        or isinstance(target_width, bool)
        or not MIN_WIDTH <= target_width <= MAX_WIDTH
    ):
        raise ValueError("Invalid target width.")

    lines = [line.rstrip("\n\r") for line in lines]
    lines = [line for line in lines if line.strip()]

    if not lines:
        raise ValueError("Source skull is empty.")

    source_width = max(len(line) for line in lines)
    source_height = len(lines)

    if source_width == 0:
        raise ValueError("Invalid source width.")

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

            average = (
                sum(values) / len(values)
                if values else 0
            )

            index = round(average * (len(RAMP) - 1))
            output_line.append(RAMP[index])

        result.append("".join(output_line).rstrip())

    return result


def generate_compact_skull(target_width=DEFAULT_WIDTH):
    """Generate compact skull without modifying existing files."""

    if not SOURCE.is_file():
        raise FileNotFoundError(
            f"Original skull file not found: {SOURCE}"
        )

    original = SOURCE.read_text(
        encoding="utf-8"
    ).splitlines()

    compact = resize_ascii(original, target_width)

    return "\n".join(compact) + "\n"


if __name__ == "__main__":
    try:
        result = generate_compact_skull()
        print(result)
        print(f"Width: {DEFAULT_WIDTH} columns")

    except (OSError, ValueError) as error:
        print(f"Compact skull generation failed: {error}")

