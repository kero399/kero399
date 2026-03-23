"""
Copilot Agent – Terminal UI entry point.

Usage:
    python -m agent          (or: copilot-agent)
    copilot-agent --help
"""

import sys
import os
import argparse

# ---------------------------------------------------------------------------
# Try to import Rich; install it if missing
# ---------------------------------------------------------------------------
def _ensure_rich():
    try:
        import rich
    except ImportError:
        import subprocess
        subprocess.run([sys.executable, "-m", "pip", "install", "rich"], check=True)


_ensure_rich()

from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt
from rich.text import Text
from rich.live import Live
from rich.spinner import Spinner
from rich import print as rprint

from .config import MODEL, API_TOKEN, SYSTEM_PROMPT, COPILOT_API_BASE
from .agent import agent_step, _get_client, _execute_tool

console = Console()

BANNER = """
╔══════════════════════════════════════════════════════════╗
║          🤖  Copilot Agent – Terminal Interface          ║
║                                                          ║
║  Type your request in Arabic or English.                 ║
║  Commands:  /exit  /clear  /help  /model  /cwd          ║
╚══════════════════════════════════════════════════════════╝
"""

HELP_TEXT = """
**Available commands:**

| Command | Description |
|---------|-------------|
| `/exit` or `/quit` | Exit the agent |
| `/clear` | Clear conversation history |
| `/help` | Show this help message |
| `/model` | Show current model |
| `/cwd` | Show current working directory |
| `/tools` | List all available tools |

**Tips:**
- You can ask the agent to browse websites, edit files, run commands, and install packages.
- The agent remembers the conversation context across turns.
- Use Ctrl+C or `/exit` to quit.
"""

TOOLS_TEXT = """
**Available Tools:**

1. `browse_web(url)` – Fetch & read a webpage
2. `search_web(query)` – DuckDuckGo search
3. `read_file(path)` – Read a file
4. `write_file(path, content)` – Create/overwrite a file
5. `append_file(path, content)` – Append to a file
6. `edit_file(path, old_text, new_text)` – Replace text in a file
7. `list_directory(path)` – List directory contents
8. `delete_file(path)` – Delete a file/directory
9. `find_files(pattern, base_path)` – Glob file search
10. `run_command(command)` – Execute shell commands
11. `get_current_directory()` – Get current directory
12. `change_directory(path)` – Change directory
13. `install_python_package(package)` – pip install
14. `install_system_package(package)` – apt/brew install
15. `install_npm_package(package)` – npm install
"""


def _check_token():
    """Warn if no API token is configured."""
    if not API_TOKEN:
        console.print(
            Panel(
                "[bold yellow]⚠️  No API token found![/bold yellow]\n\n"
                "Set one of these environment variables:\n"
                "  • [cyan]COPILOT_TOKEN[/cyan] – GitHub Copilot token\n"
                "  • [cyan]GITHUB_TOKEN[/cyan] – GitHub personal access token (with copilot scope)\n"
                "  • [cyan]OPENAI_API_KEY[/cyan] – OpenAI API key\n\n"
                "Example:\n"
                "  [green]export GITHUB_TOKEN=your_token_here[/green]\n"
                "  [green]copilot-agent[/green]",
                title="[bold red]Authentication Required[/bold red]",
                border_style="red",
            )
        )
        sys.exit(1)


def _print_banner():
    console.print(f"[bold cyan]{BANNER}[/bold cyan]")
    console.print(f"  [dim]Model:[/dim] [bold green]{MODEL}[/bold green]")
    console.print(f"  [dim]API Base:[/dim] [dim]{COPILOT_API_BASE}[/dim]")
    console.print(f"  [dim]Working directory:[/dim] [dim]{os.getcwd()}[/dim]")
    console.print()


def _render_tool_call(name: str, args_str: str):
    """Print a tool call indicator."""
    try:
        import json
        args = json.loads(args_str) if args_str else {}
        args_display = ", ".join(f"{k}={repr(v)[:60]}" for k, v in args.items())
    except Exception:
        args_display = args_str[:100]
    console.print(
        f"  [dim]🔧 Calling tool:[/dim] [bold yellow]{name}[/bold yellow]"
        f"[dim]({args_display})[/dim]"
    )


def _render_response(text: str):
    """Render the assistant's response as Markdown."""
    if text:
        console.print(
            Panel(
                Markdown(text),
                title="[bold green]🤖 Copilot Agent[/bold green]",
                border_style="green",
                padding=(1, 2),
            )
        )


def run_agent(single_query: str = None):
    """Run the interactive agent loop (or process a single query)."""
    _check_token()
    _print_banner()

    try:
        client = _get_client()
    except RuntimeError as exc:
        console.print(f"[bold red]Error:[/bold red] {exc}")
        sys.exit(1)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    # Single-query (non-interactive) mode
    if single_query:
        messages.append({"role": "user", "content": single_query})
        with console.status("[bold cyan]Thinking...[/bold cyan]", spinner="dots"):
            response_text, messages = agent_step(client, messages)
        _render_response(response_text)
        return

    # Interactive loop
    console.print("[dim]Type [bold]/help[/bold] for commands, [bold]Ctrl+C[/bold] or [bold]/exit[/bold] to quit.[/dim]\n")

    while True:
        try:
            user_input = Prompt.ask("[bold blue]You[/bold blue]").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Goodbye! 👋[/dim]")
            break

        if not user_input:
            continue

        # Handle built-in commands
        if user_input.lower() in ("/exit", "/quit"):
            console.print("[dim]Goodbye! 👋[/dim]")
            break
        elif user_input.lower() == "/clear":
            messages = [{"role": "system", "content": SYSTEM_PROMPT}]
            console.clear()
            _print_banner()
            console.print("[dim]Conversation cleared.[/dim]\n")
            continue
        elif user_input.lower() == "/help":
            console.print(Panel(Markdown(HELP_TEXT), title="Help", border_style="cyan"))
            continue
        elif user_input.lower() == "/tools":
            console.print(Panel(Markdown(TOOLS_TEXT), title="Tools", border_style="cyan"))
            continue
        elif user_input.lower() == "/model":
            console.print(f"[dim]Current model:[/dim] [bold green]{MODEL}[/bold green]")
            continue
        elif user_input.lower() == "/cwd":
            console.print(f"[dim]Current directory:[/dim] [bold]{os.getcwd()}[/bold]")
            continue

        # Send to agent
        messages.append({"role": "user", "content": user_input})

        # We do a streaming-aware loop that shows tool calls in real-time
        with console.status("[bold cyan]Thinking...[/bold cyan]", spinner="dots") as status:
            # Monkey-patch _execute_tool to show tool calls
            import agent.agent as _agent_module
            original_execute = _agent_module._execute_tool

            def _tracked_execute(name, args):
                status.stop()
                _render_tool_call(name, args)
                result = original_execute(name, args)
                status.start()
                return result

            _agent_module._execute_tool = _tracked_execute
            try:
                response_text, messages = agent_step(client, messages)
            finally:
                _agent_module._execute_tool = original_execute

        _render_response(response_text)
        console.print()


def main():
    parser = argparse.ArgumentParser(
        prog="copilot-agent",
        description="Copilot-powered AI agent with web, file, and shell tools.",
    )
    parser.add_argument(
        "query",
        nargs="?",
        help="Single query to run non-interactively (optional).",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="Override the model (e.g. gpt-4o, gpt-4o-mini).",
    )
    parser.add_argument(
        "--api-base",
        default=None,
        help="Override the API base URL.",
    )
    args = parser.parse_args()

    # Apply overrides
    if args.model:
        import agent.config as cfg
        cfg.MODEL = args.model
    if args.api_base:
        import agent.config as cfg
        cfg.COPILOT_API_BASE = args.api_base

    run_agent(single_query=args.query)


if __name__ == "__main__":
    main()
