import sys

from modules.quickflow.command_manager import load_commands


def show_help():
    commands = load_commands()

    print("\n")
    print("╔══════════════════════════════════════════╗")
    print("║            TMX QUICKFLOW                 ║")
    print("║          YOUR COMMANDS LIST              ║")
    print("╠══════════════════════════════════════════╣")

    if not commands:
        print("║          No shortcuts added yet!         ║")
    else:
        print("║ SHORTCUT       ORIGINAL COMMAND           ║")
        print("╟──────────────────────────────────────────╢")

        for shortcut, command in commands.items():
            print(f"║ {shortcut:<14} {command[:26]:<26} ║")

    print("╚══════════════════════════════════════════╝")
    print("\nManage shortcuts using: python -m modules.quickflow.main")


def main():
    args = sys.argv[1:]

    if args in (["--help"], ["-h"]):
        show_help()
        return 0

    if args == ["--version"]:
        print("TMX QuickFlow 2.0.0")
        return 0

    print("TMX QuickFlow 2.0.0")
    print("Usage:")
    print("  tmx --help")
    print("  tmx --version")

    return 0


if __name__ == "__main__":
    sys.exit(main())

