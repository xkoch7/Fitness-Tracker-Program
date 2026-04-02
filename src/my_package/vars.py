import os
import tkinter as tk
from pathlib import Path
import json
import sys
# Only create root if we aren't in a headless environment
if "DISPLAY" in os.environ or os.name == 'nt':
    root = tk.Tk()
else:
    root = MagicMock()
root.title("T&X Fitness")
# Set the window size to 500 pixels wide by 850 high
root.geometry("500x850")
widgets=[]
email="a"
index=0
screen=1
current_screen=1
base_path = Path(__file__).parent
file_path = base_path / "Backend" / "UserInfo.json"
session_temp:dict
with open(file_path, 'r') as f:
    session_temp = json.load(f)
def storeInfo():
    print(session_temp)
    with open(file_path, 'w') as f:
        json.dump(session_temp,f, indent=2)
    sys.exit(0)

def changeScreen(newScreen: int) -> None:
    global screen
    screen = newScreen  # Move to the new screen