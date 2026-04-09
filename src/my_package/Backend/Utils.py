from pathlib import Path
import datetime
from functools import wraps
import time
import my_package.vars as vars

def time_func(func):
    @wraps(func)
    def time_wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        end_time = time.perf_counter()
        total_time = end_time - start_time
        screens = [0, 'loginUI', 'createAccount', 'HomeScreen',"TrackWorkout", 'HistoryScreen', 'BMIScreen' ]
        specification=''
        if func.__name__ == "setup":
            specification= screens[vars.current_screen]
        with open("log.txt", 'a') as log:
            log.write(f'Function {func.__name__}({specification}) Took {total_time:.4f} seconds \n')
        print(f'Function {func.__name__}({specification}) Took {total_time:.4f} seconds')
        return result
    return time_wrapper

base_path = Path(__file__).parent.parent
file_path = base_path / "Backend" / "UserInfo.json"
def getInfo(emailVar, passVar) -> bool:
    #opening data file in order to check if email and password entered are saved
    #used in login_UI.py when user is logging in
    
    if emailVar not in vars.session_temp['emails'].keys():
        return False
    else:
        if vars.session_temp['emails'][emailVar]!=passVar:
            #return error wrong password
            return False
        
        return True
        
            
    
#function to allow user to create account and writes information to json file
@time_func
def createAcc(emailVar, passVar):
    if not emailVar or not passVar:
         return False
    
    vars.session_temp['emails'][emailVar] = passVar
    vars.session_temp['workoutData'][emailVar] = []
    print('done')
   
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
    workout.append("(" + str(datetime.datetime.date(datetime.datetime.now())) + ")")
    workout.append(datetime.datetime.date(datetime.datetime.now()))
    
    vars.session_temp['workoutData'][email].append(workout)
    
  


@time_func
def getRecentWeight() -> str:
    from my_package.vars import email
   
    # today = datetime.datetime.date(datetime.datetime.now())
    
    # lastWeek = today - datetime.timedelta(days=7)
    totalWeight=0
    
    # workouts=vars.session_temp['workoutData'][email]
        
    # for workout in workouts:
    #     date = workout[-1]
    #     if lastWeek < date:
    #         weight = int(workout[2]) * int(workout[3]) * int(workout[4])
    #         totalWeight+=weight
    if totalWeight ==0:
        return f"You gotta move some weight  you're at 0 kgs in the past 7 days  (or write down the weight youre already moving)"
    return f"You managed to move {totalWeight} kgs  in the past 7 days! You're a beast!"

