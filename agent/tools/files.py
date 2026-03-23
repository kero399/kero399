"""File system tools: read, write, edit, list, delete."""

import os
import glob as _glob
import shutil


def read_file(path: str) -> dict:
    """
    Read the contents of a file.

    Args:
        path: Absolute or relative path to the file.

    Returns:
        dict with 'path' and 'content' keys.
    """
    try:
        path = os.path.expanduser(path)
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        return {"path": path, "content": content}
    except Exception as exc:
        return {"path": path, "content": None, "error": str(exc)}


def write_file(path: str, content: str) -> dict:
    """
    Write content to a file (creates or overwrites).

    Args:
        path: Path to the file.
        content: Content to write.

    Returns:
        dict with 'path' and 'success' keys.
    """
    try:
        path = os.path.expanduser(path)
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return {"path": path, "success": True, "bytes_written": len(content.encode("utf-8"))}
    except Exception as exc:
        return {"path": path, "success": False, "error": str(exc)}


def append_file(path: str, content: str) -> dict:
    """
    Append content to a file.

    Args:
        path: Path to the file.
        content: Content to append.

    Returns:
        dict with 'path' and 'success' keys.
    """
    try:
        path = os.path.expanduser(path)
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(content)
        return {"path": path, "success": True}
    except Exception as exc:
        return {"path": path, "success": False, "error": str(exc)}


def edit_file(path: str, old_text: str, new_text: str) -> dict:
    """
    Replace a specific string in a file with new text.

    Args:
        path: Path to the file.
        old_text: Exact text to find and replace.
        new_text: Replacement text.

    Returns:
        dict with 'path', 'success', and 'replacements' keys.
    """
    try:
        path = os.path.expanduser(path)
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        count = content.count(old_text)
        if count == 0:
            return {"path": path, "success": False, "error": "old_text not found in file"}
        new_content = content.replace(old_text, new_text)
        with open(path, "w", encoding="utf-8") as f:
            f.write(new_content)
        return {"path": path, "success": True, "replacements": count}
    except Exception as exc:
        return {"path": path, "success": False, "error": str(exc)}


def list_directory(path: str = ".") -> dict:
    """
    List files and directories at a given path.

    Args:
        path: Directory path to list (default: current directory).

    Returns:
        dict with 'path' and 'entries' (list of dicts with name, type, size).
    """
    try:
        path = os.path.expanduser(path)
        entries = []
        for entry in sorted(os.scandir(path), key=lambda e: (e.is_file(), e.name)):
            stat = entry.stat(follow_symlinks=False)
            entries.append(
                {
                    "name": entry.name,
                    "type": "dir" if entry.is_dir() else "file",
                    "size": stat.st_size if entry.is_file() else None,
                }
            )
        return {"path": os.path.abspath(path), "entries": entries}
    except Exception as exc:
        return {"path": path, "entries": [], "error": str(exc)}


def delete_file(path: str) -> dict:
    """
    Delete a file or empty directory.

    Args:
        path: Path to delete.

    Returns:
        dict with 'path' and 'success' keys.
    """
    try:
        path = os.path.expanduser(path)
        if os.path.isdir(path):
            shutil.rmtree(path)
        else:
            os.remove(path)
        return {"path": path, "success": True}
    except Exception as exc:
        return {"path": path, "success": False, "error": str(exc)}


def find_files(pattern: str, base_path: str = ".") -> dict:
    """
    Find files matching a glob pattern.

    Args:
        pattern: Glob pattern (e.g. '**/*.py').
        base_path: Base directory to search in.

    Returns:
        dict with 'pattern', 'base_path', and 'matches'.
    """
    try:
        base_path = os.path.expanduser(base_path)
        full_pattern = os.path.join(base_path, pattern)
        matches = _glob.glob(full_pattern, recursive=True)
        matches = [os.path.relpath(m, base_path) for m in matches]
        return {"pattern": pattern, "base_path": os.path.abspath(base_path), "matches": matches}
    except Exception as exc:
        return {"pattern": pattern, "base_path": base_path, "matches": [], "error": str(exc)}
