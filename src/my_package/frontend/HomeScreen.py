from Backend.Utils import getRecentWeight, time_func
import sys
import my_package.vars as vars
#function to acces the tracking screen in order to effectively track workouts (currently working on)
def openTrackingScreen():
    from my_package.vars import changeScreen
    changeScreen(4) 

def openBMIScreen(root,tk):
    from my_package.vars import changeScreen
    changeScreen(6)
    
#function to acces the home screen main ui to access all info (currently working on)
def openHistoryScreen(root,tk):
    from my_package.vars import changeScreen
    changeScreen(5)
    
#function to open settings screen implemented to add a more personal touch to the program (currently working on)
def openSettingsScreen(root,tk):
    underConst=tk.Label(root, text="Settings Screen - Under Construction", font=("Helvetica", 16)) 
    # dont put pack on same line makes the var a NoneType
    underConst.grid(column=1, row=7)
    root.after(2000, lambda: underConst.grid_forget())  
    
def logUserOut():
    import my_package.vars as vars
    vars.email =''
    vars.changeScreen(1) 

#function to set up all buttons and labels actually adding something to the visuals and functionality
# returns list of widgets that get deleted on screen change 
@time_func
def setup(root,tk) -> list:
    root.grid_columnconfigure(0, weight=1)
    root.grid_columnconfigure(2, weight=1)
    recentweight= getRecentWeight()
    welcomeLabel=tk.Label(root, text="Welcome to T&X Fitness!", font=("Helvetica", 16))
    welcomeLabel.grid(column=1, row=0, pady=20, padx=100)
    reportLabel= tk.Label(root, text=recentweight,font=("Helvetica", 15),wraplength=450)
    reportLabel.grid(column=1, row=8, pady=20,padx=50)
    trackBtn = tk.Button(root, text="Track Workout", width=20, height=2,command=lambda: openTrackingScreen())
    trackBtn.grid(column=1, row=2, pady=10, padx=100)
    historyBtn = tk.Button(root, text="View History", width=20, height=2, command=lambda: openHistoryScreen(root,tk))
    historyBtn.grid(column=1, row=3, pady=10, padx=100)
    closeBtn = tk.Button(root, text="Exit", width=20, height=2, command=lambda: vars.storeInfo())
    closeBtn.grid(column=1, row=7, pady=10, padx=100)
    settingsBtn = tk.Button(root, text="Settings", width=20, height=2, command=lambda: openSettingsScreen(root,tk))
    settingsBtn.grid(column=1, row=4, pady=10, padx=100)
    logOutBtn = tk.Button(root, text="Log Out", width=20, height=2, command = lambda:logUserOut())
    logOutBtn.grid(column=1, row=6, pady=10, padx=100)
    BMIBtn = tk.Button(root, text="Calculate BMI", width=20, height=2, command=lambda: openBMIScreen(root, tk))
    BMIBtn.grid(column=1, row=5, pady=10,padx=100)
    return [welcomeLabel, trackBtn, historyBtn, settingsBtn, logOutBtn, reportLabel,BMIBtn,closeBtn]
    

if __name__ == "__main__":
    import tkinter as tk
    root= tk.Tk()
    #setting title and page size
    root.title("T&X Fitness")
    root.geometry("500x850")
    setup(root,tk)
    root.mainloop()