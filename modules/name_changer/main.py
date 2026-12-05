import os


# ==========================================
# CONFIGURATION
# ==========================================

# File used to store the user's name.
TMX_FILE = os.path.expanduser("~/.tmx-toolkit-name")


# ==========================================
# NAME MANAGEMENT FUNCTIONS
# ==========================================

def create_name():
    """Create a new name or update the existing one."""

    name = input("Enter your name: ").strip()

    # Reject empty input.
    if not name:
        print("Name cannot be empty.")
        return

    try:
        # Write mode creates the file or overwrites existing content.
        with open(TMX_FILE, "w", encoding="utf-8") as file:
            file.write(name)

        print(f"\nCongratulations, {name}! Your name was saved successfully.")

    except OSError as error:
        print(f"Unable to save name: {error}")


def delete_name():
    """Delete the saved name after user confirmation."""

    # Check whether a saved name exists.
    if not os.path.isfile(TMX_FILE):
        print("No saved name exists.")
        return

    confirm = input(
        "Are you sure you want to delete your name? (y/n): "
    ).strip().lower()

    if confirm == "y":
        try:
            os.remove(TMX_FILE)
            print("Name deleted successfully.")

        except OSError as error:
            print(f"Unable to delete name: {error}")

    elif confirm == "n":
        print("Deletion cancelled.")

    else:
        print("Invalid confirmation. Please enter y or n.")


def view_name():
    """Display the currently saved name."""

    # Check whether the name file exists.
    if not os.path.isfile(TMX_FILE):
        print("No name saved.")
        return

    try:
        with open(TMX_FILE, "r", encoding="utf-8") as file:
            name = file.read()

        print(f"\nSaved name: {name}")

    except OSError as error:
        print(f"Unable to read name: {error}")


# ==========================================
# MAIN MENU
# ==========================================

def main():
    """Display the menu and control program execution."""

    while True:

        print("\n========== TMX-TOOLKIT ==========")
        print("          NAME CHANGER")
        print("================================")
        print("1. Create or Update Name")
        print("2. Delete Name")
        print("3. View Name")
        print("4. Back to Main Menu")
        print("================================")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            create_name()

        elif choice == "2":
            delete_name()

        elif choice == "3":
            view_name()

        elif choice == "4":
            print("\nReturning to main menu!")
            break

        else:
            print("Invalid option. Please choose between 1 and 4.")


# ==========================================
# PROGRAM ENTRY POINT
# ==========================================

if __name__ == "__main__":
    main()

