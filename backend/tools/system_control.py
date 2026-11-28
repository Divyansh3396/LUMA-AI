"""
LUMA AI - Windows System Control
Stages 5, 8, 16: read-only system status and limited, explicit controls.

Public functions retained for backend compatibility:
    get_system_info, system_summary, volume_up, volume_down, volume_mute,
    wifi_control, take_screenshot, lock_computer, restart_computer,
    shutdown_computer

Safety:
- System status is read-only.
- Power actions require explicit confirmation.
- No arbitrary shell command is accepted.
- Bluetooth changes are not attempted without a separate device-specific flow.
"""
from __future__ import annotations

import os
import platform
import subprocess
import time
from typing import Dict, Optional

CREATE_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def _result(success: bool, message: str, **extra) -> Dict:
    return {"success": success, "message": message, **extra}


def _windows_only() -> Optional[Dict]:
    if os.name != "nt":
        return _result(False, "This system-control feature is supported only on Windows.")
    return None


def get_system_info() -> Dict:
    """Collect basic status without changing system settings."""
    info = {
        "success": True,
        "platform": platform.platform(),
        "system": platform.system(),
        "release": platform.release(),
        "version": platform.version(),
        "machine": platform.machine(),
        "processor": platform.processor() or "Unknown",
        "cpu_percent": None,
        "ram_total_gb": None,
        "ram_available_gb": None,
        "ram_percent": None,
        "disk_total_gb": None,
        "disk_free_gb": None,
        "disk_percent": None,
        "boot_time": None,
    }

    # Optional dependency: if psutil is installed, provide richer metrics.
    try:
        import psutil  # type: ignore
        info["cpu_percent"] = psutil.cpu_percent(interval=0.25)
        memory = psutil.virtual_memory()
        info["ram_total_gb"] = round(memory.total / (1024 ** 3), 2)
        info["ram_available_gb"] = round(memory.available / (1024 ** 3), 2)
        info["ram_percent"] = memory.percent
        disk = psutil.disk_usage(os.environ.get("SystemDrive", "C:") + os.sep)
        info["disk_total_gb"] = round(disk.total / (1024 ** 3), 2)
        info["disk_free_gb"] = round(disk.free / (1024 ** 3), 2)
        info["disk_percent"] = disk.percent
        info["boot_time"] = time.strftime(
            "%Y-%m-%d %H:%M:%S",
            time.localtime(psutil.boot_time()),
        )
    except Exception as exc:
        info["metrics_note"] = (
            "Install psutil for CPU/RAM/disk metrics. "
            f"Detailed metrics unavailable: {exc}"
        )

    return info


def system_summary() -> Dict:
    """Human-readable summary compatible with the backend."""
    info = get_system_info()
    if not info.get("success"):
        return info

    parts = [
        f"Operating system: {info.get('system')} {info.get('release')}",
        f"Processor: {info.get('processor')}",
    ]
    if info.get("cpu_percent") is not None:
        parts.append(f"CPU usage: {info['cpu_percent']}%")
    if info.get("ram_percent") is not None:
        parts.append(
            f"RAM: {info['ram_percent']}% used "
            f"({info['ram_available_gb']} GB available of {info['ram_total_gb']} GB)"
        )
    if info.get("disk_percent") is not None:
        parts.append(
            f"System drive: {info['disk_percent']}% used "
            f"({info['disk_free_gb']} GB free of {info['disk_total_gb']} GB)"
        )
    return {"success": True, "message": "\n".join(parts), "info": info}


def _send_media_key(key_code: int, label: str) -> Dict:
    blocked = _windows_only()
    if blocked:
        return blocked
    try:
        # Windows multimedia key through PowerShell/.NET SendKeys is not reliable;
        # use a tiny fixed PowerShell call and never interpolate user text.
        script = (
            "$w=Add-Type -MemberDefinition "
            "'[DllImport(\"user32.dll\")] public static extern void keybd_event(byte bVk, byte bScan, uint dwFlags, UIntPtr dwExtraInfo);' "
            "-Name NativeKey -Namespace Luma -PassThru; "
            f"$w::keybd_event({key_code},0,0,[UIntPtr]::Zero); "
            f"$w::keybd_event({key_code},0,2,[UIntPtr]::Zero)"
        )
        completed = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
            capture_output=True, text=True, timeout=8,
            creationflags=CREATE_NO_WINDOW,
        )
        if completed.returncode == 0:
            return _result(True, f"Volume {label} command sent.")
        return _result(False, f"Windows did not accept the volume {label} command.")
    except Exception as exc:
        return _result(False, f"Could not change volume: {exc}")


def volume_up() -> Dict:
    """Increase volume by one step."""
    # VK_VOLUME_UP = 0xAF
    return _send_media_key(0xAF, "up")


def volume_down() -> Dict:
    """Decrease volume by one step."""
    # VK_VOLUME_DOWN = 0xAE
    return _send_media_key(0xAE, "down")


def volume_mute() -> Dict:
    """Toggle mute."""
    # VK_VOLUME_MUTE = 0xAD
    return _send_media_key(0xAD, "mute toggle")


def wifi_control(action: str) -> Dict:
    """
    Report Wi-Fi adapter state. This function is deliberately read-only;
    it does not enable/disable adapters or alter connectivity.
    """
    blocked = _windows_only()
    if blocked:
        return blocked
    action = str(action or "status").strip().lower()
    if action not in {"status", "check", "show", "on", "off", "enable", "disable"}:
        return _result(False, "Use wifi_control('status') to inspect Wi-Fi state.")
    try:
        completed = subprocess.run(
            ["netsh.exe", "wlan", "show", "interfaces"],
            capture_output=True, text=True, timeout=8,
            creationflags=CREATE_NO_WINDOW,
        )
        output = (completed.stdout or "").strip()
        if completed.returncode != 0 or not output:
            return _result(False, "Could not read Wi-Fi status.", details=completed.stderr.strip())
        # Do not make changes for on/off requests; return state only.
        return _result(
            True,
            "Wi-Fi status retrieved. This safe version does not toggle adapters.",
            status=output,
            requested_action=action,
        )
    except Exception as exc:
        return _result(False, f"Could not read Wi-Fi status: {exc}")


def take_screenshot(save_path: Optional[str] = None) -> Dict:
    """Capture a screenshot to a requested path or the temp directory."""
    blocked = _windows_only()
    if blocked:
        return blocked
    try:
        from PIL import ImageGrab  # type: ignore
    except Exception:
        return _result(False, "Screenshot support requires Pillow. Install it with: pip install pillow")

    try:
        if not save_path:
            import tempfile
            save_path = os.path.join(tempfile.gettempdir(), f"luma_screenshot_{int(time.time())}.png")
        save_path = os.path.abspath(os.path.expanduser(save_path))
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        image = ImageGrab.grab(all_screens=True)
        image.save(save_path, format="PNG")
        return _result(True, "Screenshot captured.", path=save_path)
    except Exception as exc:
        return _result(False, f"Could not capture screenshot: {exc}")


def lock_computer() -> Dict:
    """Lock the current Windows session (no data is lost)."""
    blocked = _windows_only()
    if blocked:
        return blocked
    try:
        subprocess.Popen(
            ["rundll32.exe", "user32.dll,LockWorkStation"],
            shell=False, creationflags=CREATE_NO_WINDOW,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        return _result(True, "Lock command sent.")
    except Exception as exc:
        return _result(False, f"Could not lock the computer: {exc}")


def _power_action(kind: str, confirmation: str, delay_seconds: int = 30) -> Dict:
    blocked = _windows_only()
    if blocked:
        return blocked
    if confirmation != "I CONFIRM LUMA POWER ACTION":
        return _result(
            False,
            "Power action not performed. Pass confirmation='I CONFIRM LUMA POWER ACTION' after asking the user.",
            requires_confirmation=True,
        )
    delay = max(10, min(int(delay_seconds), 120))
    args = ["shutdown.exe", "/s" if kind == "shutdown" else "/r", "/t", str(delay)]
    try:
        subprocess.Popen(
            args, shell=False,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=CREATE_NO_WINDOW,
        )
        return _result(True, f"{kind.title()} scheduled in {delay} seconds.", delay_seconds=delay)
    except Exception as exc:
        return _result(False, f"Could not schedule {kind}: {exc}")


def shutdown_computer(confirmation: str = "", delay_seconds: int = 30) -> Dict:
    """Schedule shutdown only after explicit confirmation."""
    return _power_action("shutdown", confirmation, delay_seconds)


def restart_computer(confirmation: str = "", delay_seconds: int = 30) -> Dict:
    """Schedule restart only after explicit confirmation."""
    return _power_action("restart", confirmation, delay_seconds)


def cancel_shutdown() -> Dict:
    """Cancel a pending shutdown or restart."""
    blocked = _windows_only()
    if blocked:
        return blocked
    try:
        completed = subprocess.run(
            ["shutdown.exe", "/a"], capture_output=True, text=True,
            timeout=8, creationflags=CREATE_NO_WINDOW,
        )
        if completed.returncode == 0:
            return _result(True, "Pending shutdown/restart cancelled.")
        return _result(False, "No pending shutdown or restart was found.")
    except Exception as exc:
        return _result(False, f"Could not cancel pending power action: {exc}")


def bluetooth_control(action: str) -> Dict:
    """Safe status-only placeholder; changing device state needs separate approval."""
    action = str(action or "status").strip().lower()
    if action not in {"status", "check", "show", "on", "off", "enable", "disable"}:
        return _result(False, "Use 'status', 'on', or 'off'.")
    return _result(
        False,
        "Bluetooth changing is not enabled in this safe module. Check Bluetooth in Windows Settings.",
        requested_action=action,
        settings_uri="ms-settings:bluetooth",
    )
