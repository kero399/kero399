"""Package and tool installation helper."""

import subprocess
import sys
import os


def install_python_package(package: str) -> dict:
    """
    Install a Python package using pip.

    Args:
        package: Package name (optionally with version spec, e.g. 'requests>=2.28').

    Returns:
        dict with 'package', 'success', 'output' keys.
    """
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", package],
            capture_output=True,
            text=True,
            timeout=120,
        )
        output = result.stdout + result.stderr
        return {
            "package": package,
            "success": result.returncode == 0,
            "output": output[-3000:] if len(output) > 3000 else output,
        }
    except Exception as exc:
        return {"package": package, "success": False, "output": str(exc)}


def install_system_package(package: str) -> dict:
    """
    Install a system package using apt-get (Debian/Ubuntu) or brew (macOS).

    Args:
        package: Package name.

    Returns:
        dict with 'package', 'success', 'output' keys.
    """
    try:
        # Detect package manager
        if os.path.exists("/usr/bin/apt-get") or os.path.exists("/usr/local/bin/apt-get"):
            cmd = ["sudo", "apt-get", "install", "-y", package]
        elif os.path.exists("/usr/local/bin/brew"):
            cmd = ["brew", "install", package]
        elif os.path.exists("/usr/bin/dnf"):
            cmd = ["sudo", "dnf", "install", "-y", package]
        else:
            return {
                "package": package,
                "success": False,
                "output": "No supported package manager found (apt-get, brew, dnf).",
            }

        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,
        )
        output = result.stdout + result.stderr
        return {
            "package": package,
            "success": result.returncode == 0,
            "output": output[-3000:] if len(output) > 3000 else output,
        }
    except Exception as exc:
        return {"package": package, "success": False, "output": str(exc)}


def install_npm_package(package: str, global_install: bool = False) -> dict:
    """
    Install an npm package.

    Args:
        package: Package name.
        global_install: Whether to install globally (default: False).

    Returns:
        dict with 'package', 'success', 'output' keys.
    """
    try:
        cmd = ["npm", "install"]
        if global_install:
            cmd.append("-g")
        cmd.append(package)
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=120,
        )
        output = result.stdout + result.stderr
        return {
            "package": package,
            "success": result.returncode == 0,
            "output": output[-3000:] if len(output) > 3000 else output,
        }
    except Exception as exc:
        return {"package": package, "success": False, "output": str(exc)}
