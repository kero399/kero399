"""Core agent loop with tool-calling support."""

import json
import os
import sys
from typing import Any

from .config import COPILOT_API_BASE, API_TOKEN, MODEL, MAX_HISTORY_TURNS, SYSTEM_PROMPT
from .tools.web import browse_web, search_web
from .tools.files import (
    read_file, write_file, append_file, edit_file,
    list_directory, delete_file, find_files,
)
from .tools.shell import run_command, get_current_directory, change_directory
from .tools.install import install_python_package, install_system_package, install_npm_package


# ---------------------------------------------------------------------------
# Tool registry
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "browse_web",
            "description": "Fetch and read the text content of a webpage.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "The URL to browse."},
                },
                "required": ["url"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_web",
            "description": "Search the web using DuckDuckGo and return a list of results.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "The search query."},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the contents of a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to the file."},
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write content to a file (creates or overwrites).",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to the file."},
                    "content": {"type": "string", "description": "Content to write."},
                },
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "append_file",
            "description": "Append content to a file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to the file."},
                    "content": {"type": "string", "description": "Content to append."},
                },
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "edit_file",
            "description": "Replace a specific string in a file with new text.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to the file."},
                    "old_text": {"type": "string", "description": "Exact text to replace."},
                    "new_text": {"type": "string", "description": "Replacement text."},
                },
                "required": ["path", "old_text", "new_text"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_directory",
            "description": "List files and directories at a given path.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Directory path (default: '.').", "default": "."},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "delete_file",
            "description": "Delete a file or directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to delete."},
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "find_files",
            "description": "Find files matching a glob pattern.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pattern": {"type": "string", "description": "Glob pattern (e.g. '**/*.py')."},
                    "base_path": {"type": "string", "description": "Base directory (default: '.')."},
                },
                "required": ["pattern"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_command",
            "description": "Run a shell command and return its output.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Shell command to execute."},
                    "cwd": {"type": "string", "description": "Working directory (optional)."},
                    "timeout": {"type": "integer", "description": "Timeout in seconds (default: 30)."},
                },
                "required": ["command"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_current_directory",
            "description": "Get the current working directory.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "change_directory",
            "description": "Change the current working directory.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Directory path to change to."},
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "install_python_package",
            "description": "Install a Python package using pip.",
            "parameters": {
                "type": "object",
                "properties": {
                    "package": {"type": "string", "description": "Package name (e.g. 'requests>=2.28')."},
                },
                "required": ["package"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "install_system_package",
            "description": "Install a system package using apt-get (Linux) or brew (macOS).",
            "parameters": {
                "type": "object",
                "properties": {
                    "package": {"type": "string", "description": "Package name."},
                },
                "required": ["package"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "install_npm_package",
            "description": "Install an npm package.",
            "parameters": {
                "type": "object",
                "properties": {
                    "package": {"type": "string", "description": "Package name."},
                    "global_install": {
                        "type": "boolean",
                        "description": "Install globally (default: false).",
                    },
                },
                "required": ["package"],
            },
        },
    },
]

# Map tool name -> callable
TOOL_FUNCTIONS: dict[str, Any] = {
    "browse_web": browse_web,
    "search_web": search_web,
    "read_file": read_file,
    "write_file": write_file,
    "append_file": append_file,
    "edit_file": edit_file,
    "list_directory": list_directory,
    "delete_file": delete_file,
    "find_files": find_files,
    "run_command": run_command,
    "get_current_directory": get_current_directory,
    "change_directory": change_directory,
    "install_python_package": install_python_package,
    "install_system_package": install_system_package,
    "install_npm_package": install_npm_package,
}


# ---------------------------------------------------------------------------
# OpenAI client (lazy import so the package can be imported without it)
# ---------------------------------------------------------------------------

def _get_client():
    """Create and return an OpenAI client configured for Copilot or OpenAI."""
    try:
        from openai import OpenAI
    except ImportError:
        print("openai package not found. Installing...", file=sys.stderr)
        import subprocess
        subprocess.run([sys.executable, "-m", "pip", "install", "openai"], check=True)
        from openai import OpenAI

    token = API_TOKEN
    if not token:
        raise RuntimeError(
            "No API token found. Set one of: COPILOT_TOKEN, GITHUB_TOKEN, or OPENAI_API_KEY."
        )

    return OpenAI(api_key=token, base_url=COPILOT_API_BASE)


# ---------------------------------------------------------------------------
# Tool executor
# ---------------------------------------------------------------------------

def _execute_tool(name: str, arguments: str) -> str:
    """Execute a tool call and return the result as a JSON string."""
    func = TOOL_FUNCTIONS.get(name)
    if func is None:
        return json.dumps({"error": f"Unknown tool: {name}"})
    try:
        args = json.loads(arguments) if arguments else {}
        result = func(**args)
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as exc:
        return json.dumps({"error": str(exc)})


# ---------------------------------------------------------------------------
# Agent step
# ---------------------------------------------------------------------------

def agent_step(client, messages: list[dict]) -> tuple[str, list[dict]]:
    """
    Run one agent step: call the model, execute any tool calls, and return
    the final assistant text response plus the updated message history.
    """
    # Trim history to avoid token limits
    system_msgs = [m for m in messages if m["role"] == "system"]
    non_system = [m for m in messages if m["role"] != "system"]
    if len(non_system) > MAX_HISTORY_TURNS * 2:
        non_system = non_system[-(MAX_HISTORY_TURNS * 2):]
    messages = system_msgs + non_system

    while True:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
        )
        msg = response.choices[0].message

        # Add assistant message to history
        messages.append(msg.model_dump(exclude_unset=False))

        # If no tool calls, we're done
        if not msg.tool_calls:
            return msg.content or "", messages

        # Execute all tool calls
        for tool_call in msg.tool_calls:
            tool_result = _execute_tool(
                tool_call.function.name,
                tool_call.function.arguments,
            )
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": tool_result,
                }
            )
