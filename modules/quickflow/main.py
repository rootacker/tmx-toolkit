
from modules.quickflow.command_manager import (
    load_commands,
    add_command,
    edit_command,
    delete_command,
    reset_shortcuts,
)

from modules.quickflow.autosuggestion import (
    toggle_autosuggestion,
    is_autosuggestion_enabled,
    disable_autosuggestion,
)


def pause():
    input("\nPress Enter to continue...")


def add_new_command():
    print("\n--- ADD NEW COMMAND ---")

    command = input("Enter real command: ").strip()
    shortcut = input("Enter shortcut name: ").strip()

    try:
        add_command(shortcut, command)
    except (ValueError, RuntimeError, OSError) as error:
        print(f"Error: {error}")


def edit_selected_command(shortcut):
    commands = load_commands()

    print(f"\nCurrent shortcut: {shortcut}")
    print(f"Current command: {commands[shortcut]}")

    new_command = input("\nEnter new real command: ").strip()
    new_shortcut = input("Enter new shortcut name: ").strip()

    try:
        edit_command(shortcut, new_shortcut, new_command)
    except (ValueError, RuntimeError, OSError) as error:
        print(f"Error: {error}")


def delete_menu():
    while True:
        commands = load_commands()

        print("\n--- DELETE COMMAND ---")

        if not commands:
            print("No commands available.")
            input("\nPress Enter to go back...")
            return

        shortcuts = list(commands.keys())

        for number, shortcut in enumerate(shortcuts, start=1):
            print(f"[{number}] {shortcut} → {commands[shortcut]}")

        print("\n[0] Back")

        choice = input("\nSelect command to delete: ").strip()

        if choice == "0":
            return

        if not choice.isdigit() or not (1 <= int(choice) <= len(shortcuts)):
            print("Invalid selection.")
            continue

        shortcut = shortcuts[int(choice) - 1]

        print(f"\nShortcut: {shortcut}")
        print(f"Command: {commands[shortcut]}")

        confirm = input("Confirm delete? (y/n): ").strip().lower()

        if confirm == "y":
            try:
                delete_command(shortcut)
            except (ValueError, RuntimeError, OSError) as error:
                print(f"Error: {error}")
        else:
            print("Delete cancelled.")

        pause()


def commands_menu():
    while True:
        commands = load_commands()
        shortcuts = list(commands.keys())

        print("\n")
        print("╔════════════════════════════════════╗")
        print("║          YOUR COMMANDS             ║")
        print("╠════════════════════════════════════╣")

        if commands:
            for number, shortcut in enumerate(shortcuts, start=1):
                print(
                    f"║ [{number}] {shortcut:<8} → "
                    f"{commands[shortcut][:16]:<16} ║"
                )
        else:
            print("║       No commands added yet!       ║")

        print("╠════════════════════════════════════╣")
        print("║ [0]   Add New Command              ║")

        if commands:
            print("║ [00]  Delete Command               ║")

        print("║ [000] Back                         ║")
        print("╚════════════════════════════════════╝")

        choice = input("\nChoose an option: ").strip()

        if choice == "000":
            return

        elif choice == "0":
            add_new_command()
            pause()

        elif choice == "00" and commands:
            delete_menu()

        elif choice.isdigit() and 1 <= int(choice) <= len(shortcuts):
            edit_selected_command(shortcuts[int(choice) - 1])
            pause()

        else:
            print("Invalid option.")
            pause()


def main():
    while True:
        status = (
            "ON" if is_autosuggestion_enabled() else "OFF"
        )

        print("\n")
        print("╔════════════════════════════════════╗")
        print("║           TMX QUICKFLOW            ║")
        print("╠════════════════════════════════════╣")
        print("║                                    ║")
        print("║  [1] Add / Edit Commands           ║")
        print("║  [2] Reset to Default              ║")
        print(f"║  [3] Autosuggestion: {status:<16}║")
        print("║  [4] Back                          ║")
        print("║                                    ║")
        print("╚════════════════════════════════════╝")

        choice = input("\nChoose an option: ").strip()

        if choice == "1":
            commands_menu()

        elif choice == "2":
            confirm = input(
                "Reset QuickFlow shortcuts and autosuggestion settings? (y/n): "
            ).strip().lower()

            if confirm == "y":
                try:
                    disable_autosuggestion()
                    reset_shortcuts()
                except (RuntimeError, OSError) as error:
                    print(f"Reset failed: {error}")

            else:
                print("Reset cancelled.")

            pause()

        elif choice == "3":
            try:
                toggle_autosuggestion()
            except (RuntimeError, OSError) as error:
                print(f"Autosuggestion error: {error}")

            pause()

        elif choice == "4":
            break

        else:
            print("Invalid option.")
            pause()


if __name__ == "__main__":
    main()

