import sys
import os
# add src/ to the path so `my_package` can be imported no matter where main is run from
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
import my_package.vars as vars  # noqa: E402
from my_package.Frontend import theme  # noqa: E402
import my_package.Frontend.HomeScreen as HomeScreen  # noqa: E402
import my_package.Frontend.LoginUI as loginUI  # noqa: E402
import my_package.Frontend.createAccount as createAccount  # noqa: E402
import my_package.Frontend.TrackWorkout as TrackWorkout  # noqa: E402
import my_package.Frontend.BMICalculator as BMIScreen  # noqa: E402
import my_package.Frontend.History as HistoryScreen  # noqa: E402
import my_package.Frontend.Settings as SettingsScreen  # noqa: E402
# setting different screens from other files
screens = [0, loginUI, createAccount, HomeScreen, TrackWorkout, HistoryScreen, BMIScreen, SettingsScreen]


def load_screen():
    if 0 < vars.screen < len(screens):
        # Remove old widgets completely (not just hide them) so they don't pile up
        for widget in vars.widgets:
            widget.destroy()
        # Load new screen
        vars.widgets = screens[vars.screen].setup(vars.root, vars.tk)


def check_screen():
    if 0 < vars.screen < len(screens):
        if vars.screen != vars.current_screen:
            vars.current_screen = vars.screen
            load_screen()
    # Schedule next screen check
    vars.root.after(100, check_screen)


# Initialize and start the app
def main():
    theme.apply(vars.root)
    # save the session when the window is closed with the X button too
    vars.root.protocol("WM_DELETE_WINDOW", vars.storeInfo)
    vars.current_screen = vars.screen
    load_screen()
    check_screen()
    vars.root.mainloop()


if __name__ == '__main__':
    main()
