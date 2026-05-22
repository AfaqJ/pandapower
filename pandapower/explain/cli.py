"""
CLI entry point.

Commands
--------
pandapower-explain status    — check Ollama connectivity and model availability
pandapower-explain version   — print package version
"""

from __future__ import annotations

import sys


def main(argv: list[str] | None = None) -> None:
    args = (argv or sys.argv)[1:]

    if not args or args[0] in ("-h", "--help"):
        _print_help()
        return

    cmd = args[0]

    if cmd == "status":
        _cmd_status()
    elif cmd == "version":
        from pandapower.explain import __version__
        print(f"pandapower-explain {__version__}")
    else:
        print(f"Unknown command: {cmd}", file=sys.stderr)
        _print_help()
        sys.exit(1)


def _cmd_status() -> None:
    from pandapower.explain.llm.client import is_available, list_models
    from pandapower.explain.core.config import get_config

    cfg = get_config()
    print(f"Ollama host : {cfg.ollama_host}")
    print(f"Model       : {cfg.model}")

    if is_available():
        print("Ollama      : ✓ running")
        models = list_models()
        if models:
            print("Models      :", ", ".join(models))
            model_base = cfg.model.split(":")[0]
            if any(m.startswith(model_base) for m in models):
                print(f"Target model: ✓ {cfg.model} is available")
            else:
                print(f"Target model: ✗ '{cfg.model}' not found — run: ollama pull {cfg.model}")
        else:
            print("Models      : (none pulled yet) — run: ollama pull", cfg.model)
    else:
        print("Ollama      : ✗ not running — start with: ollama serve")


def _print_help() -> None:
    print(
        "pandapower-explain — LLM diagnostic layer for pandapower\n"
        "\n"
        "Usage:\n"
        "  pandapower-explain status    Check Ollama connectivity\n"
        "  pandapower-explain version   Print version\n"
        "  pandapower-explain --help    Show this message\n"
        "\n"
        "Setup:\n"
        "  1. Install Ollama: https://ollama.com/download\n"
        "  2. Pull a model:   ollama pull llama3.1:8b\n"
        "  3. Start Ollama:   ollama serve\n"
        "  4. In your code:   import pandapower.explain; pandapower.explain.enable()"
    )


if __name__ == "__main__":
    main()
