
import json
from pathlib import Path
from datetime import datetime
from functools import wraps
import time

def time_func(func):
    @wraps(func)
    def time_wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        end_time = time.perf_counter()
        total_time = end_time - start_time
        with open("log.txt", 'a') as log:
            log.write(f'Function {func.__name__}() Took {total_time:.4f} seconds \n')
        print(f'Function {func.__name__}() Took {total_time:.4f} seconds')
        return result
    return time_wrapper

base_path = Path(__file__).parent.parent
file_path = base_path / "Backend" / "UserInfo.json"
def getInfo(emailVar, passVar) -> bool:
    #opening data file in order to check if email and password entered are saved
    #used in login_UI.py when user is logging in
    with open(file_path,"r", encoding="utf-8") as f:
        emails= json.load(f)['emails']
        if emailVar not in emails.keys():
            return False
        else:
            if emails[emailVar]!=passVar:
                #return error wrong password
                return False
            
            return True
        
            
    
#function to allow user to create account and writes information to json file

def createAcc(emailVar, passVar):
    if not emailVar or not passVar:
         return False
    with open(file_path,"r" ) as f:
        emails= json.load(f)
        emails['emails'][emailVar] = passVar
        emails['workoutData'][emailVar] = []
    
    with open(file_path,"w", encoding="utf-8") as f:
        json.dump(emails, f, indent=4)
    return True

if __name__ == "__main__":
    import tkinter as tk
    root= tk.Tk()
    em=tk.StringVar(value="test1")
    pw=tk.StringVar(value="test2")
    createAcc(em.get(), pw.get())
    
@time_func 
def addWorkout(root, tk,workout : list):
    from my_package.vars import email
    from pathlib import Path
    base_path = Path(__file__).parent.parent
    path = base_path / "Backend" / "UserInfo.json"
    # verify inputs
    def verifyWorkout(workout):
        if workout[1] == 'Select Workout' and workout[2] <= 0 and workout[3] <= 0 and workout[4] <= 0:
            return False
        return True

    if not verifyWorkout(workout):
        fillOutText=tk.Label(root, text="Please fill out all workout fields with positive, non-zero values.", font=("Helvetica", 10),fg="red")
        fillOutText.grid(row=7, column=1)
        root.after(2000, lambda: fillOutText.grid_forget())
        return False
    workout.append("(" + str(datetime.date(datetime.now())) + ")")
    workout.append(datetime.date(datetime.now()))
    with open(path, 'r') as f:
        data = json.load(f)
        data['workoutData'][email].append(workout)
    
    with open(path, 'w') as f:
        json.dump(data, f, indent=4)


@time_func
def getRecentWeight() -> str:
    from my_package.vars import email
    from pathlib import Path
    base_path = Path(__file__).parent.parent
    path = base_path / "Backend" / "UserInfo.json"
    
    today = datetime.date(datetime.now())
    day= str(today)
    day= int(day[day.find('-',5)+1:])-7
    lastWeek = today.replace(day=day)
    totalWeight=0
    
    with open(path, 'r') as f:
        data = json.load(f)
        workouts=data['workoutData'][email]
        
    for workout in workouts:
        date = workout[-1]
        if lastWeek < date:
            weight = int(workout[2]) * int(workout[3]) * int(workout[4])
            totalWeight+=weight
    return f"You managed to move {totalWeight} in the past 7 days! You're a beast!"

