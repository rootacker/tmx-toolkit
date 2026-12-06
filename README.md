
# 🚀 TMX-Toolkit

**A modular, Python-based toolkit designed to customize and improve the Termux experience.**

TMX-Toolkit brings useful Termux utilities together in one simple, menu-driven application.

![Platform](https://img.shields.io/badge/Platform-Termux-green)
![Python](https://img.shields.io/badge/Language-Python-blue)
![Version](https://img.shields.io/badge/Version-1.0.0-orange)
![Status](https://img.shields.io/badge/Status-Stable-success)

---

## ✨ Features

### 1. Name Changer
- Create and customize your Termux name.
- Update an existing name.
- View the saved name.
- Delete the saved name.

### 2. Prompt Customizer
- Customize the Termux command prompt.
- Personalize username and hostname.
- Customize prompt symbols and colors.
- Save prompt configuration.

### 3. Banner & Text Art Generator
- Generate text banners.
- Display Premium Skull Art.
- Generate Compact Skull Art.
- Automatically adjust artwork to terminal width.
- Display artwork in red.
- Save generated banners.

### 4. QuickFlow
- Create custom command shortcuts.
- Edit and delete saved shortcuts.
- View saved shortcuts.
- Generate shell aliases automatically.
- Bash tab completion support.
- Optional command autosuggestions.
- Enable or disable autosuggestions.
- Reset QuickFlow configuration safely.

### 5. Termux Startup Customization
- Configure startup welcome messages.
- Configure startup banner display.
- Manage startup shell configuration.
- Prevent duplicate managed configuration entries.
- Create backups before supported shell configuration changes.
- Preserve existing personal shell configurations outside managed sections.
- Preserve existing personal skull banner files.

---

## 📋 Requirements

- Android device
- Termux
- Python 3
- Git

**Root access is not required.**

---

## 📥 Installation

### Step 1: Update Termux packages

    pkg update && pkg upgrade -y

### Step 2: Install required packages

    pkg install git python -y

### Step 3: Clone the repository

    git clone https://github.com/rootacker/tmx-toolkit.git

### Step 4: Enter the project directory

    cd tmx-toolkit

### Step 5: Run the installer

    bash install.sh

The installer validates project files, checks Python availability, compiles Python modules and installs the `tmx` launcher.

---

## ▶️ Usage

Launch TMX-Toolkit:

    tmx

Follow the interactive menu to access the available utilities.

### Available Commands

| Command | Description |
|:---|:---|
| `tmx` | Open the main toolkit |
| `tmx --help` | Display help information |
| `tmx --version` | Display toolkit version |
| `tmx --shortcuts` | Display saved QuickFlow shortcuts |

---

## 🎨 Banner Output

Generated banners are stored in:

    ~/tmx-toolkit-banners/

Startup banner:

    ~/tmx-toolkit-banners/skull.txt

Original skull source:

    ~/tmx-toolkit-banners/skull-original.txt

Existing personal banner files are preserved when already present.

---

## ⚡ QuickFlow Configuration

QuickFlow stores its configuration in:

    ~/.config/tmx-toolkit/

| File | Purpose |
|:---|:---|
| `quickflow.json` | Saved shortcuts |
| `quickflow-settings.json` | QuickFlow settings |
| `quickflow-completion.bash` | Bash completion |

QuickFlow reset removes its managed shortcuts and shell configuration while preserving the main TMX launcher.

---

## 🛡️ Configuration & Backups

TMX-Toolkit uses managed configuration sections and backup mechanisms for supported Termux shell configuration changes.

The toolkit aims to:

- Avoid duplicate managed shell configuration entries.
- Preserve unrelated user configurations outside managed sections.
- Avoid overwriting existing personal banner files.
- Keep QuickFlow reset separate from the main toolkit launcher.
- Create shell configuration backups before supported changes.

**Always keep your own backups of important Termux configuration files.**

---

## 📁 Project Structure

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
            └── main.py

---

## 📌 Project Status

**Stable v1.0.0 — Released**

TMX-Toolkit combines Termux customization utilities and QuickFlow command management in one interface.

---

## 👨‍💻 Author

**rootacker**

- GitHub: [rootacker](https://github.com/rootacker)
- Repository: [TMX-Toolkit](https://github.com/rootacker/tmx-toolkit)
- Release: [v1.0.0](https://github.com/rootacker/tmx-toolkit/releases/tag/v1.0.0)
