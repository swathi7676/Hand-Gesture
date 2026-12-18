
import os
import subprocess
from pathlib import Path


def lock_windows():
    """Lock the Windows computer."""
    subprocess.run(
        ["rundll32.exe", "user32.dll,LockWorkStation"],
        check=True
    )

    return "Windows lock command executed."


def take_screenshot():
    """Capture the full Windows screen and save it."""

    screenshot_folder = (
        Path.home() / "Pictures" / "GestureScreenshots"
    )

    screenshot_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    screenshot_path = (
        screenshot_folder / "screenshot.png"
    )

    powershell_script = r"""
    Add-Type -AssemblyName System.Drawing
    Add-Type -AssemblyName System.Windows.Forms

    $bounds = [System.Windows.Forms.SystemInformation]::VirtualScreen

    $bitmap = New-Object System.Drawing.Bitmap(
        $bounds.Width,
        $bounds.Height
    )

    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)

    $graphics.CopyFromScreen(
        $bounds.Left,
        $bounds.Top,
        0,
        0,
        $bitmap.Size
    )

    $bitmap.Save(
        $env:GESTURE_SCREENSHOT_PATH,
        [System.Drawing.Imaging.ImageFormat]::Png
    )

    $graphics.Dispose()
    $bitmap.Dispose()
    """

    env = os.environ.copy()
    env["GESTURE_SCREENSHOT_PATH"] = str(screenshot_path)

    subprocess.run(
        [
            "powershell.exe",
            "-NoProfile",
            "-Command",
            powershell_script
        ],
        check=True,
        env=env,
        capture_output=True,
        text=True
    )

    return f"Screenshot saved: {screenshot_path}"
