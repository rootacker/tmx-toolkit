import sys

from modules.quickflow.command_manager import load_commands


VERSION = "1.0.0"


def show_help():
    print("""
TMX-TOOLKIT v1.0.0

Usage:
  tmx                 Open the main toolkit
  tmx --help          Show this help
  tmx --version       Show version
  tmx --shortcuts     Show saved QuickFlow shortcuts

Features:
  Name Changer
  Prompt Customizer
  Banner & Text Art Generator
  QuickFlow
  Termux Startup Settings

To manage QuickFlow commands, open TMX-Toolkit and select QuickFlow.
""")


def show_shortcuts():
    commands = load_commands()

    print("\n========== QUICKFLOW SHORTCUTS ==========")

    if not commands:
        print("No shortcuts saved yet.")
    else:
        for shortcut, command in commands.items():
            print(f"{shortcut:<15} -> {command}")

    print("=========================================")


def main():
    args = sys.argv[1:]

    if args in (["--help"], ["-h"]):
        show_help()
        return 0

    if args == ["--version"]:
        print(f"TMX-TOOLKIT {VERSION}")
        return 0

    if args == ["--shortcuts"]:
        show_shortcuts()
        return 0

    if args:
        print(f"Unknown option: {args[0]}")
        print("Run 'tmx --help' for usage.")
        return 2

    try:
        from main import main as toolkit_main
        toolkit_main()
    except KeyboardInterrupt:
        print("\nTMX-Toolkit closed.")
        return 130

    return 0


if __name__ == "__main__":
    sys.exit(main())
