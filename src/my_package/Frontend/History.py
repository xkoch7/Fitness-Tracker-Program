import sys
import os
if __name__ == "__main__":
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
import my_package.vars as vars  # noqa: E402
from my_package.Backend.Utils import deleteWorkout, formatNumber, getWorkouts, time_func, workoutVolume  # noqa: E402
from my_package.Frontend import theme  # noqa: E402

PAGE_SIZE = 4


def openHomeScreen():
    vars.changeScreen(3)


def openTrackingScreen():
    vars.changeScreen(4)


def entryCard(parent, tk, workout, position, onDelete):
    card = theme.card(parent)
    top = tk.Frame(card, bg=theme.SURFACE)
    top.pack(fill="x")
    theme.label(top, str(workout[0]).upper(), 8, "bold", theme.RED_HOVER).pack(side="left")
    # older entries were saved without a date
    date = str(workout[5]).strip("()") if len(workout) > 5 else "No date"
    theme.label(top, date, 9, color=theme.MUTED).pack(side="right")

    middle = tk.Frame(card, bg=theme.SURFACE)
    middle.pack(fill="x", pady=(2, 0))
    theme.label(middle, workout[1], 14, "bold", anchor="w").pack(side="left")
    theme.Button(middle, "✕", lambda: onDelete(position), kind="ghost", pady=0, padx=6).pack(side="right")

    detail = f"{workout[3]} sets x {workout[2]} reps @ {formatNumber(workout[4])} kg   ·   {formatNumber(workoutVolume(workout))} kg volume"
    theme.wrap(theme.label(card, detail, 10, color=theme.MUTED, anchor="w", justify="left")).pack(fill="x")
    return card


@time_func
def cycleEntries(tk, listFrame, pager, step):
    # vars.index is the position of the first workout shown (newest first)
    workouts = getWorkouts()
    lastPage = max(0, (len(workouts) - 1) // PAGE_SIZE * PAGE_SIZE)
    vars.index = min(max(0, vars.index + step * PAGE_SIZE), lastPage)

    for child in listFrame.winfo_children():
        child.destroy()
    prevBtn, pageLabel, nextBtn, summaryLabel = pager

    if not workouts:
        empty = theme.card(listFrame)
        empty.pack(fill="x")
        theme.label(empty, "No workouts logged yet.", 14, "bold").pack(anchor="w")
        theme.label(empty, "Log your first session and it'll show up here.", 10, color=theme.MUTED).pack(anchor="w", pady=(2, 12))
        theme.Button(empty, "TRACK A WORKOUT", openTrackingScreen).pack(anchor="w")
        summaryLabel.configure(text="")
    else:
        totalVolume = sum(workoutVolume(w) for w in workouts)
        summaryLabel.configure(text=f"{len(workouts)} workouts logged   ·   {formatNumber(totalVolume)} kg moved in total")

        def onDelete(position):
            deleteWorkout(position)
            cycleEntries(tk, listFrame, pager, 0)

        newestFirst = list(reversed(range(len(workouts))))
        for position in newestFirst[vars.index:vars.index + PAGE_SIZE]:
            entryCard(listFrame, tk, workouts[position], position, onDelete).pack(fill="x", pady=(0, 8))

    pages = max(1, -(-len(workouts) // PAGE_SIZE))
    pageLabel.configure(text=f"Page {vars.index // PAGE_SIZE + 1} of {pages}")
    prevBtn.setEnabled(vars.index > 0)
    nextBtn.setEnabled(vars.index < lastPage)


@time_func
def setup(root, tk) -> list:
    page, body = theme.page(root)
    theme.header(body, "Workout History")

    summaryLabel = theme.label(body, "", 10, color=theme.MUTED, anchor="w")
    summaryLabel.pack(fill="x", pady=(0, 10))

    pagerRow = tk.Frame(body, bg=theme.BG)
    pagerRow.pack(fill="x", side="bottom", pady=(8, 0))
    pagerRow.grid_columnconfigure((0, 2), weight=1, uniform="pager")
    pagerRow.grid_columnconfigure(1, weight=1)
    listFrame = tk.Frame(body, bg=theme.BG)
    listFrame.pack(fill="both", expand=True)

    prevBtn = theme.Button(pagerRow, "←  Previous", lambda: cycleEntries(tk, listFrame, pager, -1), kind="secondary")
    prevBtn.grid(row=0, column=0, sticky="ew")
    pageLabel = theme.label(pagerRow, "", 10, color=theme.MUTED)
    pageLabel.grid(row=0, column=1)
    nextBtn = theme.Button(pagerRow, "Next  →", lambda: cycleEntries(tk, listFrame, pager, 1), kind="secondary")
    nextBtn.grid(row=0, column=2, sticky="ew")
    pager = (prevBtn, pageLabel, nextBtn, summaryLabel)

    cycleEntries(tk, listFrame, pager, 0)
    return [page]


if __name__ == "__main__":
    theme.runStandalone(setup)
