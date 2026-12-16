"""Opens DOS-BOT in its own terminal window.   Run:  python launch.py   (or double-click run.bat)"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    venv_python = ROOT / ".venv" / "Scripts" / "python.exe"
    python = str(venv_python) if venv_python.exists() else sys.executable
    if os.name == "nt":
        subprocess.Popen([python, str(ROOT / "main.py")], cwd=ROOT,
                         creationflags=subprocess.CREATE_NEW_CONSOLE)
    else:
        print("launch.py opens a new window on Windows only. Run:  python main.py")


if __name__ == "__main__":
    main()
