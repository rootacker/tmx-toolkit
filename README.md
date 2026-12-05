# TMX-Toolkit

A modular Python-based toolkit designed to provide useful utilities for Termux users.
## Features

### 1. Name Changer

- Create a personalized name.
- Update an existing name.
- View the saved name.
- Delete the saved name with confirmation.

### 2. Termux Startup Customization

- Configure a personalized startup welcome message.
- Detect existing startup configurations.
- Migrate older welcome configurations.
- Create a backup before migrating an existing welcome configuration.
- Prevent duplicate configuration entries.

## Project Structure

    tmx-toolkit/
    ├── main.py
    ├── README.md
    ├── .gitignore
    └── modules/
        ├── __init__.py
        ├── termux_setup.py
        └── name_changer/
            ├── __init__.py
            └── main.py

## Requirements

- Android device
- Termux
- Python 3

## Installation

Clone the repository:

    git clone https://github.com/rootacker/tmx-toolkit.git

Enter the project directory:

    cd tmx-toolkit

## Usage

Run the toolkit:

    python main.py

Follow the menu instructions to access the available tools.

## Backup Information

During migration of an existing legacy welcome configuration, TMX-Toolkit creates a backup:

    .bash_profile.tmx-backup

## Project Status

Currently under development. More utilities and improvements will be added in future releases.
