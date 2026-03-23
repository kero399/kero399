"""Shell command execution tool."""

import subprocess
import os
import shlex


# Commands that are blocked for safety
_BLOCKED_COMMANDS = {
    "rm -rf /",
    "rm -rf /*",
    ":(){ :|:& };:",  # fork bomb
    "mkfs",
    "dd if=/dev/random",
    "dd if=/dev/zero of=/dev/",
}


def _is_blocked(command: str) -> bool:
    """Check if a command is blocked."""
    cmd_stripped = command.strip()
    for blocked in _BLOCKED_COMMANDS:
        if blocked in cmd_stripped:
            return True
    return False


def run_command(command: str, cwd: str = None, timeout: int = 30) -> dict:
    """
    Run a shell command and return its output.

    Args:
        command: Shell command to execute.
        cwd: Working directory (default: current directory).
        timeout: Timeout in seconds (default: 30).

    Returns:
        dict with 'command', 'stdout', 'stderr', 'returncode' keys.
    """
    if _is_blocked(command):
        return {
            "command": command,
            "stdout": "",
            "stderr": "Command blocked for safety reasons.",
            "returncode": -1,
        }
    try:
        cwd = os.path.expanduser(cwd) if cwd else None
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=cwd,
            env={**os.environ},
        )
        stdout = result.stdout
        stderr = result.stderr
        # Limit output length
        if len(stdout) > 10000:
            stdout = stdout[:10000] + "\n[... output truncated ...]"
        if len(stderr) > 3000:
            stderr = stderr[:3000] + "\n[... stderr truncated ...]"
        return {
            "command": command,
            "stdout": stdout,
            "stderr": stderr,
            "returncode": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {
            "command": command,
            "stdout": "",
            "stderr": f"Command timed out after {timeout} seconds.",
            "returncode": -1,
        }
    except Exception as exc:
        return {
            "command": command,
            "stdout": "",
            "stderr": str(exc),
            "returncode": -1,
        }


def get_current_directory() -> dict:
    """
    Get the current working directory.

    Returns:
        dict with 'cwd' key.
    """
    return {"cwd": os.getcwd()}


def change_directory(path: str) -> dict:
    """
    Change the current working directory.

    Args:
        path: Directory path to change to.

    Returns:
        dict with 'cwd' and 'success' keys.
    """
    try:
        path = os.path.expanduser(path)
        os.chdir(path)
        return {"cwd": os.getcwd(), "success": True}
    except Exception as exc:
        return {"cwd": os.getcwd(), "success": False, "error": str(exc)}
