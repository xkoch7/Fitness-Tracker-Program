import sys
import os
import queue
import threading
import datetime
if __name__ == "__main__":
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
import my_package.vars as vars  # noqa: E402
from my_package.Backend.Utils import addWorkout, formatNumber, getWorkouts, time_func, workoutDate  # noqa: E402
from my_package.Frontend import theme  # noqa: E402

WORKOUT_OPTIONS = {
    'Chest': ['Bench Press', 'Incline Dumbbell Press', 'Chest Fly', 'Push-ups'],
    'Back': ['Pull-ups', 'Deadlifts', 'Bent-over Rows', 'Lat Pulldown'],
    'Legs': ['Squats', 'Lunges', 'Leg Press', 'Calf Raises'],
    'Arms': ['Bicep Curls', 'Tricep Dips', 'Hammer Curls', 'Skull Crushers'],
    'Cardio': ['Running', 'Cycling', 'Rowing', 'Jump Rope'],
    'Core/Abs': ['Plank', 'Crunches', 'Hanging Leg Raises', 'Russian Twists'],
    'Shoulders': ['Overhead Press', 'Lateral Raises', 'Face Pulls', 'Shrugs'],
}
MUSCLE_GROUPS = list(WORKOUT_OPTIONS) + ["Other"]
OTHER = "Other..."


def backToHome():
    vars.changeScreen(3)


class RestTimer:
    """Rest timer between sets.

    The countdown runs on a background thread. tkinter widgets may only be touched
    from the main thread, so the thread puts the seconds left into a queue and the
    UI reads them with root.after.
    """

    def __init__(self, widget, onTick):
        self.widget = widget
        self.onTick = onTick
        self.stopEvent = threading.Event()
        self.thread = None
        self.ticks = queue.Queue()
        self.pollJob = None

    def start(self, seconds):
        self.stop()
        self.stopEvent = threading.Event()
        self.ticks = queue.Queue()
        self.thread = threading.Thread(target=self.countdown, args=(seconds, self.stopEvent, self.ticks), daemon=True)
        self.thread.start()
        self.poll()

    @staticmethod
    def countdown(seconds, stopEvent, ticks):
        for remaining in range(seconds, -1, -1):
            ticks.put(remaining)
            # wait() returns True straight away if stop() is called
            if remaining and stopEvent.wait(1):
                return

    def poll(self):
        self.pollJob = None
        if not self.widget.winfo_exists():
            self.stop()
            return
        while not self.ticks.empty():
            self.onTick(self.ticks.get_nowait())
        if self.thread is not None and (self.thread.is_alive() or not self.ticks.empty()):
            self.pollJob = self.widget.after(100, self.poll)

    def stop(self):
        self.stopEvent.set()
        if self.pollJob is not None:
            self.widget.after_cancel(self.pollJob)
            self.pollJob = None


def workoutName(muscleGroup, workout, otherWorkout) -> str:
    if muscleGroup.get() == "Other" or workout.get() == OTHER:
        return otherWorkout.get().strip()
    return workout.get()


@time_func
def updateWorkoutList(muscleGroup, workout, workoutMenu):
    # swap the workout choices to match the selected muscle group
    group = muscleGroup.get()
    workoutMenu.setOptions(WORKOUT_OPTIONS.get(group, []) + [OTHER])
    workout.set(OTHER if group == "Other" else 'Select Workout')


@time_func
def submitWorkout(muscleGroup, workout, otherWorkout, reps, sets, weight, statusLabel) -> bool:
    if muscleGroup.get() == "Select Group":
        theme.flash(statusLabel, "Pick a muscle group first.")
        return False
    name = workoutName(muscleGroup, workout, otherWorkout)
    if name in ("", "Select Workout"):
        theme.flash(statusLabel, "Choose a workout (or type its name).")
        return False
    try:
        repsValue = int(reps.get())
        setsValue = int(sets.get())
        weightValue = float(weight.get() or 0)
    except ValueError:
        theme.flash(statusLabel, "Reps and sets must be whole numbers.")
        return False
    if weightValue.is_integer():
        weightValue = int(weightValue)

    if not addWorkout([muscleGroup.get(), name, repsValue, setsValue, weightValue]):
        theme.flash(statusLabel, "Please fill out all workout fields with positive, non-zero values.")
        return False
    theme.flash(statusLabel, f"Logged {name}: {setsValue} x {repsValue} @ {formatNumber(weightValue)} kg", "success")
    return True


def todaysWorkouts() -> list:
    today = datetime.date.today()
    return [w for w in getWorkouts() if workoutDate(w) == today]


@time_func
def setup(root, tk) -> list:
    page, body = theme.page(root)
    theme.header(body, "Track Workout")

    muscleGroup = tk.StringVar(value='Select Group')
    workout = tk.StringVar(value='Select Workout')
    otherWorkout = tk.StringVar()
    reps = tk.StringVar()
    sets = tk.StringVar()
    weight = tk.StringVar()

    # ---- exercise + numbers ----
    form = theme.card(body, "Exercise")
    form.pack(fill="x")
    choices = tk.Frame(form, bg=theme.SURFACE)
    choices.pack(fill="x")
    choices.grid_columnconfigure((0, 1), weight=1, uniform="choice")

    theme.label(choices, "MUSCLE GROUP", 8, "bold", theme.MUTED).grid(row=0, column=0, sticky="w", pady=(0, 4))
    opMenu = theme.Dropdown(choices, muscleGroup, MUSCLE_GROUPS)
    opMenu.grid(row=1, column=0, sticky="ew", padx=(0, 6))

    workoutLabel = theme.label(choices, "WORKOUT", 8, "bold", theme.MUTED)
    workoutLabel.grid(row=0, column=1, sticky="w", padx=(6, 0), pady=(0, 4))
    subOpMenu = theme.Dropdown(choices, workout, [OTHER])
    subOpMenu.grid(row=1, column=1, sticky="ew", padx=(6, 0))

    otherField = theme.field(form, "Workout name", otherWorkout)

    numbers = tk.Frame(form, bg=theme.SURFACE)
    numbers.pack(fill="x", pady=(12, 0))
    numbers.grid_columnconfigure((0, 1, 2), weight=1, uniform="numbers")
    repsField = theme.field(numbers, "Reps", reps, numeric=True)
    repsField.grid(row=0, column=0, sticky="ew", padx=(0, 6))
    setsField = theme.field(numbers, "Sets", sets, numeric=True)
    setsField.grid(row=0, column=1, sticky="ew", padx=6)
    weightField = theme.field(numbers, "Weight (kg)", weight, numeric=True)
    weightField.grid(row=0, column=2, sticky="ew", padx=(6, 0))

    def showOtherField(*args):
        if not form.winfo_exists():
            return
        if muscleGroup.get() == "Other" or workout.get() == OTHER:
            otherField.pack(fill="x", pady=(12, 0), before=numbers)
            otherField.entry.focus_set()
        else:
            otherField.pack_forget()
    muscleGroup.trace_add("write", lambda *a: updateWorkoutList(muscleGroup, workout, subOpMenu))
    workout.trace_add("write", showOtherField)

    statusLabel = theme.status(body)

    def submit(event=None):
        if submitWorkout(muscleGroup, workout, otherWorkout, reps, sets, weight, statusLabel):
            showToday()
    addWorkoutBtn = theme.Button(body, "ADD WORKOUT", submit)
    addWorkoutBtn.pack(fill="x", pady=(14, 0))
    statusLabel.pack(fill="x", pady=(6, 6))
    for entryField in (repsField, setsField, weightField, otherField):
        entryField.entry.bind("<Return>", submit)

    # ---- rest timer ----
    timerCard = theme.card(body, "Rest timer")
    timerCard.pack(fill="x")
    timeLabel = theme.label(timerCard, "00:00", 30, color=theme.FAINT, family=theme.DISPLAY)
    timeLabel.pack(anchor="w")

    def onTick(remaining):
        if remaining == 0:
            timeLabel.configure(text="GO!", fg=theme.RED_HOVER)
            timeLabel.bell()
        else:
            timeLabel.configure(text=f"{remaining // 60:02d}:{remaining % 60:02d}",
                                fg=theme.RED_HOVER if remaining <= 5 else theme.TEXT)
    timer = RestTimer(timeLabel, onTick)
    timeLabel.bind("<Destroy>", lambda e: timer.stop())

    def stopTimer():
        timer.stop()
        timeLabel.configure(text="00:00", fg=theme.FAINT)

    presets = tk.Frame(timerCard, bg=theme.SURFACE)
    presets.pack(fill="x", pady=(8, 0))
    presets.grid_columnconfigure(tuple(range(5)), weight=1, uniform="presets")
    for i, seconds in enumerate((30, 60, 90, 120)):
        text = f"{seconds}s" if seconds < 120 else "2m"
        theme.Button(presets, text, lambda s=seconds: timer.start(s), kind="secondary", pady=7, padx=4).grid(
            row=0, column=i, sticky="ew", padx=(0, 6))
    theme.Button(presets, "Stop", stopTimer, kind="danger", pady=7, padx=4).grid(row=0, column=4, sticky="ew")

    # ---- today's log ----
    todayCard = theme.card(body, "Logged today")
    todayCard.pack(fill="x", pady=(12, 0))
    todayList = tk.Frame(todayCard, bg=theme.SURFACE)
    todayList.pack(fill="x")

    def showToday():
        for child in todayList.winfo_children():
            child.destroy()
        entries = todaysWorkouts()
        if not entries:
            theme.label(todayList, "Nothing logged yet today - get after it.", 10, color=theme.MUTED).pack(anchor="w")
            return
        for entry in reversed(entries[-3:]):
            row = tk.Frame(todayList, bg=theme.SURFACE)
            row.pack(fill="x", pady=1)
            theme.label(row, entry[1], 10, "bold").pack(side="left")
            theme.label(row, f"{entry[3]} x {entry[2]} @ {formatNumber(entry[4])} kg", 10, color=theme.MUTED).pack(side="right")
        if len(entries) > 3:
            theme.label(todayList, f"+ {len(entries) - 3} more in History", 9, color=theme.FAINT).pack(anchor="w")
    showToday()
    return [page]


if __name__ == "__main__":
    theme.runStandalone(setup)
