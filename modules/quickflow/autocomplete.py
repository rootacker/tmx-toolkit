from pathlib import Path


COMMANDS_FILE = (
    Path.home()
    / ".config"
    / "tmx-toolkit"
    / "quickflow.json"
)


def generate_completion_script():
    return r'''# TMX QuickFlow Bash Autocomplete

_tmx_quickflow_completion() {
    local current_word="${COMP_WORDS[COMP_CWORD]}"
    local shortcuts=()

    if [[ -f "$HOME/.config/tmx-toolkit/quickflow.json" ]]; then
        mapfile -t shortcuts < <(
            python -c '
import json
from pathlib import Path

path = Path.home() / ".config/tmx-toolkit/quickflow.json"

try:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        for name in data:
            print(name)
except (OSError, ValueError):
    pass
' 2>/dev/null
        )
    fi

    COMPREPLY=(
        $(compgen -W "${shortcuts[*]}" -- "$current_word")
    )
}

complete -D -o bashdefault -o default -F _tmx_quickflow_completion
'''


def install_autocomplete():
    config_dir = COMMANDS_FILE.parent
    config_dir.mkdir(parents=True, exist_ok=True)

    completion_file = config_dir / "quickflow-completion.bash"
    completion_file.write_text(
        generate_completion_script(),
        encoding="utf-8",
    )

    print("QuickFlow autocomplete file created.")


def remove_autocomplete():
    completion_file = (
        COMMANDS_FILE.parent / "quickflow-completion.bash"
    )

    if completion_file.exists():
        completion_file.unlink()

    print("QuickFlow autocomplete file removed.")
