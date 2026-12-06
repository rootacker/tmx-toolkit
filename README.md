TMX-Toolkit

A modular Python-based toolkit designed to customize and improve the Termux experience.

TMX-Toolkit brings useful Termux utilities together in one simple menu-driven application.

Features

1. Name Changer

- Create a personalized name.
- Update an existing name.
- View the saved name.
- Delete the saved name with confirmation.

2. Prompt Customizer

- Customize the Termux command prompt.
- Personalize prompt appearance and configuration.
- Apply prompt customization through the toolkit.

3. Banner & Text Art Generator

- Create text banners.
- Display Premium Skull Art.
- Generate Compact Skull Art.
- Automatically adjust artwork to terminal width.
- Use a fixed red display color.
- Save banners to a single output file.
- Automatically overwrite the previous saved banner.

4. Termux Startup Customization

- Configure a personalized startup welcome message.
- Configure startup banner display.
- Detect existing startup configurations.
- Migrate older welcome configurations.
- Create backups before migration.
- Prevent duplicate configuration entries.

Project Structure

tmx-toolkit/
├── main.py
├── README.md
├── .gitignore
├── assets/
│   └── banners/
│       └── skull.txt
└── modules/
    ├── __init__.py
    ├── termux_setup.py
    ├── name_changer/
    │   ├── __init__.py
    │   └── main.py
    ├── prompt_customizer/
    │   ├── __init__.py
    │   └── main.py
    └── banner_generator/
        ├── __init__.py
        ├── main.py
        └── compact_skull.py

Requirements

- Android device
- Termux
- Python 3
- Git

Installation

Clone the repository:

git clone https://github.com/rootacker/tmx-toolkit.git

Enter the project directory:

cd tmx-toolkit

Usage

Run the toolkit:

python main.py

Follow the menu instructions to access the available utilities.

Banner Output

Generated banners are saved to:

~/tmx-toolkit-banners/skull.txt

Saving a new banner overwrites the previous saved banner.

Backup Information

TMX-Toolkit uses backup and safe file-update mechanisms for managed Termux startup configurations.

Project Status

Currently under development.

New utilities, customization options, and improvements will be added in future updates.

Author

rootacker

GitHub: https://github.com/rootacker
