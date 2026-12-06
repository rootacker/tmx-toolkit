TMX-Toolkit

Version 1.0.0

A modular, Python-based toolkit designed to customize and improve the Termux experience.

TMX-Toolkit brings useful Termux utilities together in one simple, menu-driven application.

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

- Generate text banners.
- Display Premium Skull Art.
- Generate Compact Skull Art.
- Automatically adjust artwork to terminal width.
- Display artwork in red.
- Save generated banners in the toolkit's banner directory.

4. QuickFlow

- Create custom command shortcuts.
- Edit and delete saved shortcuts.
- View saved shortcuts.
- Generate shell aliases automatically.
- Support Bash tab completion.
- Optional command autosuggestions.
- Enable or disable autosuggestions.
- Reset QuickFlow configuration without removing the main TMX launcher.

5. Termux Startup Customization

- Configure a personalized startup welcome message.
- Configure startup banner display.
- Detect existing startup configurations.
- Migrate older welcome configurations.
- Create backups before migration.
- Prevent duplicate configuration entries.
- Preserve existing personal shell configurations outside managed sections.

Requirements

- Android device
- Termux
- Python 3
- Git

No root access is required.

Installation

Step 1: Update Termux packages

pkg update && pkg upgrade -y

Step 2: Install required packages

pkg install git python -y

Step 3: Clone the repository

git clone https://github.com/rootacker/tmx-toolkit.git

Step 4: Enter the project directory

cd tmx-toolkit

Step 5: Run the installer

bash install.sh

The installer validates the project, checks Python availability, compiles the Python modules and installs the "tmx" launcher.

Usage

Launch TMX-Toolkit:

tmx

Follow the interactive menu to access the available utilities.

Available commands

Command| Description
"tmx"| Open the main toolkit
"tmx --help"| Display help information
"tmx --version"| Display toolkit version
"tmx --shortcuts"| Display saved QuickFlow shortcuts

Banner Output

Generated banners are stored in:

~/tmx-toolkit-banners/

The startup banner uses:

~/tmx-toolkit-banners/skull.txt

The original skull source is stored separately as:

~/tmx-toolkit-banners/skull-original.txt

Existing personal banner files are preserved by the startup setup when they already exist.

QuickFlow Configuration

QuickFlow stores its configuration under:

~/.config/tmx-toolkit/

Saved shortcuts:

~/.config/tmx-toolkit/quickflow.json

QuickFlow settings:

~/.config/tmx-toolkit/quickflow-settings.json

Bash completion:

~/.config/tmx-toolkit/quickflow-completion.bash

QuickFlow reset removes its managed shortcuts and shell configuration while preserving the main "tmx" launcher.

Configuration & Backups

TMX-Toolkit uses managed configuration sections and backup mechanisms for supported Termux shell configuration changes.

The toolkit aims to:

- Avoid duplicate shell configuration entries.
- Preserve unrelated user configurations.
- Avoid overwriting existing personal banner files.
- Keep QuickFlow reset separate from the main toolkit launcher.

Always keep your own backups of important Termux configuration files.

Project Structure

tmx-toolkit/
├── .gitignore
├── README.md
├── install.sh
├── main.py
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
    ├── banner_generator/
    │   ├── __init__.py
    │   ├── main.py
    │   └── compact_skull.py
    └── quickflow/
        ├── __init__.py
        ├── autocomplete.py
        ├── autosuggestion.py
        ├── cli.py
        ├── command_manager.py
        ├── design_manager.py
        └── main.py

Project Status

Stable v1.0.0 release preparation.

TMX-Toolkit combines Termux customization utilities and QuickFlow command management in one interface.

Author

rootacker

GitHub: https://github.com/rootacker

Repository: https://github.com/rootacker/tmx-toolkit
