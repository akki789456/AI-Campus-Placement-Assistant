"""Desktop app: runs the FastAPI server in the background and shows it in a native window.
Run:  python desktop.py      (packaged as PlacementAssistant.exe by build_exe.ps1)
If the desktop window cannot open, the app opens in your web browser instead."""
import os
import socket
import sys
import threading
import time
import traceback
import webbrowser

from app.paths import FROZEN, USER_DIR

# In the .exe there is no console, so send all print/log output to app.log next to the .exe
if FROZEN or sys.stdout is None:
    log = open(USER_DIR / "app.log", "a", encoding="utf-8", buffering=1)
    sys.stdout = sys.stderr = log

import uvicorn  # noqa: E402

from main import app  # noqa: E402


def say(msg: str):
    print(f"[App] {msg}", flush=True)


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_for_server(port: int, timeout: float = 20) -> bool:
    end = time.time() + timeout
    while time.time() < end:
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=0.5):
                return True
        except OSError:
            time.sleep(0.2)
    return False


def browser_fallback(url: str):
    say(f"Opening in your web browser instead: {url}")
    webbrowser.open(url)
    say("Keep this window open while using the app. Press Ctrl+C to stop.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass


def main():
    port = free_port()
    url = f"http://127.0.0.1:{port}"
    say("Starting server...")
    threading.Thread(
        target=uvicorn.run, daemon=True,
        kwargs={"app": app, "host": "127.0.0.1", "port": port, "log_config": None, "log_level": "warning"},
    ).start()
    if not wait_for_server(port):
        say("Server did not start. Check the errors above.")
        return
    say(f"Server ready at {url}")

    try:
        import webview  # pywebview
        say("Opening app window...")
        try:
            webview.settings["OPEN_EXTERNAL_LINKS_IN_BROWSER"] = True   # job links open in Chrome/Edge
        except Exception:
            pass
        webview.create_window("Placement Assistant", url, width=1280, height=820, min_size=(900, 600))
        webview.start()          # blocks until the window is closed
        say("Window closed. Bye!")
    except Exception:
        say("Desktop window could not open:")
        traceback.print_exc()
        browser_fallback(url)
    os._exit(0)


if __name__ == "__main__":
    main()
