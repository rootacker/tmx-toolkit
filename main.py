from modules.termux_setup import configure_termux_startup
from modules.name_changer.main import main as name_changer_main


def main():
    while True:
        print("\n========== TMX-TOOLKIT ==========")
        print("1. Name Changer")
        print("2. Exit")
        print("================================")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            name_changer_main()

        elif choice == "2":
            print("Thank you for using TMX-TOOLKIT!")
            break

        else:
            print("Invalid option. Please choose 1 or 2.")


if __name__ == "__main__":
    configure_termux_startup()
    main()
