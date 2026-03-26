from my_package.Backend import Utils  # type: ignore
import json, my_package.vars as vars # type: ignore
from unittest.mock import MagicMock
from pathlib import Path
base_path = Path(__file__).parent.parent
path = base_path / "src" / "my_package" / "Backend" / "UserInfo.json"
@Utils.time_func
def test_login():
    import tkinter as tk

    # Test creating an account (Pass)
    em=tk.StringVar(value="test1")
    pw=tk.StringVar(value="test2")
    Utils.createAcc(em.get(), pw.get())
    with open(path, 'r') as f:
        data = json.load(f)
        assert em.get() in data['emails']
        assert data['emails'][em.get()] == pw.get()
       
    pw=tk.StringVar(value="")
    # Test creating an account with empty password (Fail)
    assert not Utils.createAcc(em.get(), pw.get())
    
    # Test creating an account with empty email (Fail)
    em=tk.StringVar(value="")
    pw=tk.StringVar(value="test2")
    assert not Utils.createAcc(em.get(), pw.get())
    
    # Test email not found (Fail)
    em=tk.StringVar(value="nonexistent")
    pw=tk.StringVar(value="test2")
    assert not Utils.getInfo(em.get(), pw.get())
    
    # Test wrong password (Fail)
    em=tk.StringVar(value="test1")
    pw=tk.StringVar(value="wrongpassword")
    assert not Utils.getInfo(em.get(), pw.get())
    # Test correct login (Pass)
    em=tk.StringVar(value="test1")
    pw=tk.StringVar(value="test2")
    assert Utils.getInfo(em.get(), pw.get())
    
@Utils.time_func    
def test_workout_tracking():
    import tkinter as tk

    # Test adding a workout (Pass)
    vars.email = "test1"
    workout = ["Chest", "Bench Press", 10, 3, 100]
    Utils.addWorkout(MagicMock(), tk, workout)
    with open(path, 'r') as f:
        data = json.load(f)
        assert workout in data['workoutData'][vars.email]
        
    # Test adding an invalid workout (Fail)
    workout = ["Chest", "Select Workout", 0, 0, 0]
    assert not Utils.addWorkout(tk.Tk(),tk,workout)
    
    # Test adding two workouts and testing size  (Pass)
    workout = ["Arms", "Bicep Curls", 30, 4, 50]
    Utils.addWorkout(tk.Tk(), tk, workout)
    workout = ["Legs", "Squats", 20, 5, 150]
    Utils.addWorkout(tk.Tk(), tk, workout)
    
    with open(path, 'r') as f:
        data = json.load(f)
        assert len(data['workoutData'][vars.email]) == 3
        # del data['workoutData'][vars.email]
        # del data['emails'][vars.email]
    with open(path, 'w') as f:
        json.dump(data, f, indent=4)
        
   