"""PyWall entry point — starts the live wallpaper engine, tray icon, and control panel."""

import ctypes
import sys
import tkinter as tk
from tkinter import messagebox

from pywall.config import load_config, save_config
from pywall.engine import WallpaperEngine
from pywall.ui import PyWallUI
from pywall.win32_tray import SystemTrayIcon

ERROR_ALREADY_EXISTS = 183


def _acquire_single_instance():
    kernel32 = ctypes.windll.kernel32
    handle = kernel32.CreateMutexW(None, False, "Local\\PyWallSingleInstanceMutex")
    if not handle:
        return None, True
    already_running = kernel32.GetLastError() == ERROR_ALREADY_EXISTS
    return handle, already_running


def main() -> None:
    mutex, already_running = _acquire_single_instance()
    if already_running:
        tmp = tk.Tk()
        tmp.withdraw()
        messagebox.showinfo("PyWall", "PyWall is already running in the system tray.")
        tmp.destroy()
        return

    start_in_tray = "--tray" in sys.argv
    config = load_config()

    root = tk.Tk()
    if start_in_tray:
        root.withdraw()

    ui_holder = {}
    quitting = {"done": False}

    def on_status(msg: str) -> None:
        ui = ui_holder.get("ui")
        if ui is not None:
            root.after(0, lambda m=msg: ui.set_status(m))

    engine = WallpaperEngine(config, on_status=on_status)

    def quit_app() -> None:
        if quitting["done"]:
            return
        quitting["done"] = True
        save_config(config)
        tray.stop()
        engine.stop()
        try:
            root.quit()
            root.destroy()
        except Exception:
            pass

    ui = PyWallUI(root, engine, config, on_quit=lambda: root.after(0, quit_app))
    ui_holder["ui"] = ui

    tray = SystemTrayIcon(
        tooltip="PyWall — Live Python Wallpaper",
        on_open=lambda: root.after(0, ui.show),
        on_replay=lambda: root.after(0, ui.replay),
        on_toggle_pause=lambda: root.after(0, ui.toggle_pause),
        on_choose_photo=lambda: root.after(0, lambda: (ui.show(), ui.choose_photo())),
        on_quit=lambda: root.after(0, quit_app),
        is_paused=lambda: bool(config.get("paused", False)),
    )

    if engine.start():
        ui.set_status(f"Running ({engine.embed_mode})")
    else:
        ui.set_status("Desktop surface failed to attach.")

    tray.start()

    try:
        root.mainloop()
    finally:
        quit_app()


if __name__ == "__main__":
    main()
