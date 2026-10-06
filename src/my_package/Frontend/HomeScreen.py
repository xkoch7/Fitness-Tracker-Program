import sys
import os
if __name__ == "__main__":
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
import my_package.vars as vars  # noqa: E402
from my_package.Backend.Utils import formatNumber, getRecentWeight, getWeeklyStats, getWorkouts, time_func  # noqa: E402
from my_package.Frontend import theme  # noqa: E402


# function to access the tracking screen in order to log workouts
def openTrackingScreen():
    vars.changeScreen(4)


def openBMIScreen():
    vars.changeScreen(6)


# function to access the history screen to look back over logged workouts
def openHistoryScreen():
    vars.index = 0
    vars.changeScreen(5)


# function to open settings screen implemented to add a more personal touch to the program
def openSettingsScreen():
    vars.changeScreen(7)


def logUserOut():
    vars.saveInfo()
    vars.email = ''
    vars.changeScreen(1)


def statBlock(parent, value, caption):
    block = theme.card(parent)
    block.configure(padx=12)
    theme.label(block, value, 17, family=theme.DISPLAY).pack(anchor="w")
    theme.wrap(theme.label(block, caption.upper(), 8, "bold", theme.MUTED, justify="left")).pack(anchor="w")
    return block


# function to set up all buttons and labels actually adding something to the visuals and functionality
# returns list of widgets that get deleted on screen change
@time_func
def setup(root, tk) -> list:
    page, body = theme.page(root)
    theme.header(body, "T&X Fitness", home=False, back=("Log Out", logUserOut))

    welcomeLabel = theme.label(body, "WELCOME BACK", 9, "bold", theme.RED_HOVER, anchor="w")
    welcomeLabel.pack(fill="x")
    nameLabel = theme.label(body, vars.email or "Athlete", 20, "bold", anchor="w")
    nameLabel.pack(fill="x", pady=(0, 14))

    # weekly stats - two blocks that share the width evenly
    totalWeight, weeklyCount = getWeeklyStats()
    stats = tk.Frame(body, bg=theme.BG)
    stats.pack(fill="x")
    stats.grid_columnconfigure((0, 1, 2), weight=1, uniform="stats")
    statBlock(stats, formatNumber(totalWeight), "kg this week").grid(row=0, column=0, sticky="nsew", padx=(0, 5))
    statBlock(stats, str(weeklyCount), "workouts this week").grid(row=0, column=1, sticky="nsew", padx=5)
    statBlock(stats, str(len(getWorkouts())), "logged all time").grid(row=0, column=2, sticky="nsew", padx=(5, 0))

    reportLabel = theme.wrap(theme.label(body, getRecentWeight(), 10, color=theme.MUTED, justify="left", anchor="w"))
    reportLabel.pack(fill="x", pady=(10, 18))

    closeBtn = theme.Button(body, "SAVE & EXIT", vars.storeInfo, kind="secondary")
    closeBtn.pack(fill="x", side="bottom", pady=(14, 0))

    # main menu - tiles in a 2 column grid that stretches with the window
    menu = tk.Frame(body, bg=theme.BG)
    menu.pack(fill="both", expand=True)
    menu.grid_columnconfigure((0, 1), weight=1, uniform="menu")
    tiles = [
        ("Track Workout", "Log sets, reps and weight", openTrackingScreen),
        ("View History", "Every session you've logged", openHistoryScreen),
        ("Calculate BMI", "Quick body mass index check", openBMIScreen),
        ("Settings", "Password, data and account", openSettingsScreen),
    ]
    for i, (title, subtitle, command) in enumerate(tiles):
        row, column = divmod(i, 2)
        menu.grid_rowconfigure(row, weight=1, uniform="menu")
        theme.Tile(menu, title, subtitle, command, number=f"0{i + 1}").grid(row=row, column=column, sticky="nsew",
                                                       padx=(0, 5) if column == 0 else (5, 0), pady=5)
    return [page]


if __name__ == "__main__":
    theme.runStandalone(setup)
