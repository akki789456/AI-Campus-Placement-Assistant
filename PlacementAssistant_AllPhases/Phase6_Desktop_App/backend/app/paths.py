"""Central paths. Works both as normal Python and inside the packaged .exe (PyInstaller)."""
import sys
from pathlib import Path

FROZEN = getattr(sys, "frozen", False)                       # True inside the .exe
BACKEND_DIR = Path(__file__).resolve().parents[1]
RESOURCE_DIR = Path(sys._MEIPASS) if FROZEN else BACKEND_DIR.parent   # holds frontend/
USER_DIR = Path(sys.executable).parent if FROZEN else BACKEND_DIR      # holds .env + placement.db

FRONTEND_DIR = RESOURCE_DIR / "frontend"
ENV_FILE = USER_DIR / ".env"
DB_FILE = USER_DIR / "placement.db"
