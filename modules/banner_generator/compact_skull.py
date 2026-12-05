from pathlib import Path

SOURCE = Path.home() / "tmx-toolkit-banners" / "skull-original.txt"
OUTPUT = Path.home() / "tmx-toolkit-banners" / "skull.txt"

TARGET_WIDTH = 49

# Character density: light to dark
RAMP = " .:-=+*#%@"

def density(char):
    if char in RAMP:
        return RAMP.index(char) / (len(RAMP) - 1)
    return 0.0


def resize_ascii(lines, target_width):
    lines = [line.rstrip("\n") for line in lines]
    lines = [line for line in lines if line.strip()]

    if not lines:
        raise ValueError("Source skull is empty.")

    source_width = max(len(line) for line in lines)
    source_height = len(lines)

    # Preserve the original aspect ratio.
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
            index = round(average * (len(RAMP) - 1))
            output_line.append(RAMP[index])

        result.append("".join(output_line).rstrip())

    return result


def main():
    if not SOURCE.exists():
        print("Original skull file not found:")
        print(SOURCE)
        return

    original = SOURCE.read_text(encoding="utf-8").splitlines()
    compact = resize_ascii(original, TARGET_WIDTH)

    OUTPUT.write_text(
        "\n".join(compact) + "\n",
        encoding="utf-8"
    )

    print("Compact skull created successfully!")
    print(f"Width: {TARGET_WIDTH} columns")
    print(f"Height: {len(compact)} rows")
    print(f"Saved: {OUTPUT}")


if __name__ == "__main__":
    main()

