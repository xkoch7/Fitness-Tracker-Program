import os
import tkinter as tk
from pathlib import Path
from unittest.mock import MagicMock
import json
# Only create a real window when a display is available (CI / docker can be headless)
try:
    root = tk.Tk()
except tk.TclError:
    root = MagicMock()
root.title("T&X Fitness")
# Start at 520 x 860 but let the window be resized - every screen flexes to fit
root.geometry("520x860")
root.minsize(440, 760)
widgets = []
email = ""
index = 0
screen = 1
current_screen = 1
base_path = Path(__file__).parent
file_path = base_path / "Backend" / "UserInfo.json"
# Everything is read into this dictionary once at start up and only written back
# to the json file when needed (exit / log out) to keep file access to a minimum
session_temp: dict
with open(file_path, 'r') as f:
    session_temp = json.load(f)
session_temp.setdefault('emails', {})
session_temp.setdefault('workoutData', {})


def saveInfo() -> None:
    # write to a temp file first so a crash mid-write can't corrupt the user data
    temp_path = file_path.with_suffix(".tmp")
    with open(temp_path, 'w') as f:
        json.dump(session_temp, f, indent=2)
    os.replace(temp_path, file_path)


def storeInfo() -> None:
    saveInfo()
    root.destroy()


def changeScreen(newScreen: int) -> None:
    global screen
    screen = newScreen  # Move to the new screen
