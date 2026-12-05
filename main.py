from modules.termux_setup import configure_termux_startup
from modules.name_changer.main import main as name_changer_main
from modules.prompt_customizer.main import main as prompt_customizer_main
from modules.banner_generator.main import main as banner_generator_main


def main():
    while True:
        print("\n========== TMX-TOOLKIT ==========")
        print("1. Name Changer")
        print("2. Prompt Customizer")
        print("3. Banner & Text Art Generator")
        print("4. Exit")
        print("================================")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            name_changer_main()

        elif choice == "2":
            prompt_customizer_main()

        elif choice == "3":
            banner_generator_main()

        elif choice == "4":
            print("Thank you for using TMX-TOOLKIT!")
            break

        else:
            print("Invalid option. Please choose 1, 2, 3 or 4.")


if __name__ == "__main__":
    configure_termux_startup()
    main()

