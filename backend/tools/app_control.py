"""
LUMA AI - Application Control
Stages 5, 8, 16: allowlisted Windows app launching with safe argument handling.

Public API preserved for backend imports:
    open_application(app_name) -> {"success": bool, "message": str}

This module intentionally does not execute arbitrary shell commands.
"""
from __future__ import annotations

import os
import shutil
import subprocess
from typing import Dict, Optional


CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

# Only known, explicitly allowlisted application targets are launchable.
_APP_COMMANDS = {
    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
    "calc": ["calc.exe"],
    "paint": ["mspaint.exe"],
    "mspaint": ["mspaint.exe"],
    "explorer": ["explorer.exe"],
    "file explorer": ["explorer.exe"],
    "task manager": ["taskmgr.exe"],
    "taskmgr": ["taskmgr.exe"],
    "command prompt": ["cmd.exe"],
    "cmd": ["cmd.exe"],
    "powershell": ["powershell.exe", "-NoProfile"],
    "settings": ["cmd.exe", "/c", "start", "", "ms-settings:"],
    "windows settings": ["cmd.exe", "/c", "start", "", "ms-settings:"],
    "snipping tool": ["SnippingTool.exe"],
    "snippingtool": ["SnippingTool.exe"],
    "wordpad": ["write.exe"],
    "control panel": ["control.exe"],
    "control": ["control.exe"],
    "resource monitor": ["resmon.exe"],
    "resmon": ["resmon.exe"],
    "device manager": ["cmd.exe", "/c", "start", "", "devmgmt.msc"],
    "disk cleanup": ["cleanmgr.exe"],
}

# Browser launch uses discovered executable or Windows protocol handler.
_BROWSER_COMMANDS = {
    "chrome": ("chrome.exe", "https://www.google.com"),
    "google chrome": ("chrome.exe", "https://www.google.com"),
    "edge": ("msedge.exe", "https://www.google.com"),
    "microsoft edge": ("msedge.exe", "https://www.google.com"),
    "firefox": ("firefox.exe", "https://www.google.com"),
}

# Known URI handlers; no user-provided URI is passed to this table.
_URI_TARGETS = {
    "google": "https://www.google.com",
    "youtube": "https://www.youtube.com",
    "gmail": "https://mail.google.com",
    "github": "https://github.com",
    "chatgpt": "https://chatgpt.com",
    "linkedin": "https://www.linkedin.com",
    "whatsapp": "https://web.whatsapp.com",
    "spotify": "https://open.spotify.com",
}


def _result(success: bool, message: str, **extra) -> Dict:
    return {"success": success, "message": message, **extra}


def _windows_only() -> Optional[Dict]:
    if os.name != "nt":
        return _result(False, "Application control is supported only on Windows.")
    return None


def _launch(command: list[str], label: str) -> Dict:
    """Launch a prevalidated command without a shell."""
    blocked = _windows_only()
    if blocked:
        return blocked
    try:
        subprocess.Popen(
            command,
            shell=False,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=CREATE_NO_WINDOW,
            close_fds=True,
        )
        return _result(True, f"Opened {label}.", application=label)
    except FileNotFoundError:
        return _result(False, f"Could not find {label}. Check whether it is installed.")
    except Exception as exc:
        return _result(False, f"Could not open {label}: {exc}")


def open_application(app_name: str) -> Dict:
    """
    Open an allowlisted Windows application.

    The app name is normalized, but never interpreted as a shell command.
    Unknown names are rejected rather than executed.
    """
    if not isinstance(app_name, str) or not app_name.strip():
        return _result(False, "Please provide an application name.")

    target = " ".join(app_name.strip().lower().split())

    if target in _URI_TARGETS:
        blocked = _windows_only()
        if blocked:
            return blocked
        try:
            # URI target comes only from a fixed allowlist.
            subprocess.Popen(
                ["cmd.exe", "/c", "start", "", _URI_TARGETS[target]],
                shell=False,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=CREATE_NO_WINDOW,
            )
            return _result(True, f"Opened {target}.", application=target)
        except Exception as exc:
            return _result(False, f"Could not open {target}: {exc}")

    if target in _BROWSER_COMMANDS:
        executable, home_url = _BROWSER_COMMANDS[target]
        resolved = shutil.which(executable)
        if resolved:
            return _launch([resolved, home_url], target)
        # Windows app registration may know the browser even when PATH does not.
        return _launch(["cmd.exe", "/c", "start", "", home_url], target)

    command = _APP_COMMANDS.get(target)
    if command:
        return _launch(command.copy(), target)

    # Friendly aliases for common Microsoft apps, but only known app IDs.
    app_ids = {
        "mail": "microsoft.windowscommunicationsapps_8wekyb3d8bbwe!microsoft.windowslive.mail",
        "calendar": "microsoft.windowscommunicationsapps_8wekyb3d8bbwe!microsoft.windowslive.calendar",
        "photos": "Microsoft.Windows.Photos_8wekyb3d8bbwe!App",
        "camera": "Microsoft.WindowsCamera_8wekyb3d8bbwe!App",
        "store": "Microsoft.WindowsStore_8wekyb3d8bbwe!App",
    }
    if target in app_ids:
        blocked = _windows_only()
        if blocked:
            return blocked
        try:
            subprocess.Popen(
                ["explorer.exe", f"shell:AppsFolder\\{app_ids[target]}"],
                shell=False,
                creationflags=CREATE_NO_WINDOW,
            )
            return _result(True, f"Opened {target}.", application=target)
        except Exception as exc:
            return _result(False, f"Could not open {target}: {exc}")

    return _result(
        False,
        f"'{app_name}' is not in LUMA's approved application list. "
        "Add it explicitly to app_control.py if you want to support it.",
    )


def list_supported_applications() -> Dict:
    """Return the fixed allowlist for a UI/help panel."""
    names = sorted(set(_APP_COMMANDS) | set(_BROWSER_COMMANDS) | set(_URI_TARGETS)
                   | {"mail", "calendar", "photos", "camera", "store"})
    return {"success": True, "applications": names}
