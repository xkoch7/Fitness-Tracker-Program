import datetime
from functools import wraps
import time
import my_package.vars as vars

SCREEN_NAMES = [0, 'loginUI', 'createAccount', 'HomeScreen', 'TrackWorkout', 'HistoryScreen', 'BMIScreen',
                'SettingsScreen']


def time_func(func):
    @wraps(func)
    def time_wrapper(*args, **kwargs):
        start_time = time.perf_counter()
        result = func(*args, **kwargs)
        end_time = time.perf_counter()
        total_time = end_time - start_time
        specification = ''
        if func.__name__ == "setup" and 0 <= vars.current_screen < len(SCREEN_NAMES):
            specification = SCREEN_NAMES[vars.current_screen]
        with open("log.txt", 'a') as log:
            log.write(f'Function {func.__name__}({specification}) Took {total_time:.4f} seconds \n')
        print(f'Function {func.__name__}({specification}) Took {total_time:.4f} seconds')
        return result
    return time_wrapper


def getInfo(emailVar, passVar) -> bool:
    # checking the email and password entered against the saved accounts
    # used in LoginUI.py when user is logging in
    if emailVar not in vars.session_temp['emails'].keys():
        return False
    if vars.session_temp['emails'][emailVar] != passVar:
        # wrong password
        return False
    return True


def accountExists(emailVar) -> bool:
    return emailVar in vars.session_temp['emails']


# function to allow user to create account and stores the information in the session dictionary
@time_func
def createAcc(emailVar, passVar) -> bool:
    if not emailVar or not passVar:
        return False
    # never overwrite an existing account (that would wipe their workouts)
    if accountExists(emailVar):
        return False
    vars.session_temp['emails'][emailVar] = passVar
    vars.session_temp['workoutData'][emailVar] = []
    return True


def verifyWorkout(workout: list) -> bool:
    try:
        group, name = str(workout[0]).strip(), str(workout[1]).strip()
        reps, sets, weight = int(workout[2]), int(workout[3]), float(workout[4])
    except (IndexError, TypeError, ValueError):
        return False
    if group in ("", "Select Group") or name in ("", "Select Workout"):
        return False
    # weight can be 0 for body weight movements (pull-ups, planks...)
    return reps > 0 and sets > 0 and weight >= 0


@time_func
def addWorkout(workout: list) -> bool:
    # workout = [muscle group, workout name, reps, sets, weight]
    if not verifyWorkout(workout):
        return False
    today = datetime.date.today()
    workout.append("(" + str(today) + ")")
    # stored as text (ISO format) so it can be saved to json
    workout.append(today.isoformat())
    vars.session_temp['workoutData'].setdefault(vars.email, []).append(workout)
    return True


def getWorkouts() -> list:
    return vars.session_temp['workoutData'].get(vars.email, [])


def workoutDate(workout: list):
    # older entries were saved without a date
    if len(workout) < 7:
        return None
    try:
        return datetime.date.fromisoformat(str(workout[-1]))
    except ValueError:
        return None


def workoutVolume(workout: list) -> float:
    try:
        return int(workout[2]) * int(workout[3]) * float(workout[4])
    except (IndexError, TypeError, ValueError):
        return 0


def formatNumber(value) -> str:
    value = float(value)
    return f"{value:,.0f}" if value.is_integer() else f"{value:,.1f}"


@time_func
def getWeeklyStats() -> tuple:
    # (total weight moved, number of workouts) over the past 7 days
    lastWeek = datetime.date.today() - datetime.timedelta(days=7)
    totalWeight = 0
    count = 0
    for workout in getWorkouts():
        date = workoutDate(workout)
        if date is not None and date > lastWeek:
            totalWeight += workoutVolume(workout)
            count += 1
    return totalWeight, count


@time_func
def getRecentWeight() -> str:
    totalWeight, _ = getWeeklyStats()
    if totalWeight == 0:
        return "You gotta move some weight, you're at 0 kgs in the past 7 days (or write down the weight you're already moving)"
    return f"You managed to move {formatNumber(totalWeight)} kgs in the past 7 days! You're a beast!"


@time_func
def deleteWorkout(position: int) -> bool:
    workouts = getWorkouts()
    if 0 <= position < len(workouts):
        del workouts[position]
        return True
    return False


@time_func
def changePassword(oldPass, newPass) -> bool:
    if not newPass or not getInfo(vars.email, oldPass):
        return False
    vars.session_temp['emails'][vars.email] = newPass
    return True


@time_func
def clearHistory() -> None:
    vars.session_temp['workoutData'][vars.email] = []


@time_func
def deleteAccount() -> None:
    vars.session_temp['emails'].pop(vars.email, None)
    vars.session_temp['workoutData'].pop(vars.email, None)
