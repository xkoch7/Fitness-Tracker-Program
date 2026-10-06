import sys
import os
if __name__ == "__main__":
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
import my_package.vars as vars  # noqa: E402
from my_package.Backend.Utils import changePassword, clearHistory, deleteAccount, getWorkouts, time_func  # noqa: E402
from my_package.Frontend import theme  # noqa: E402

CONFIRM_MS = 4000


@time_func
def handlePasswordChange(oldVar, newVar1, newVar2, statusLabel) -> bool:
    if not oldVar.get() or not newVar1.get():
        theme.flash(statusLabel, "Please fill out every password field.")
        return False
    if newVar1.get() != newVar2.get():
        theme.flash(statusLabel, "New passwords do not match.")
        return False
    if not changePassword(oldVar.get(), newVar1.get()):
        theme.flash(statusLabel, "Current password is incorrect.")
        return False
    for var in (oldVar, newVar1, newVar2):
        var.set("")
    theme.flash(statusLabel, "Password updated.", "success")
    return True


def confirmButton(parent, text, action):
    """Danger button that has to be clicked twice (no pop-up dialogs needed)."""
    state = {"armed": False, "job": None}

    def reset():
        state["armed"] = False
        if button.winfo_exists():
            button.setText(text)

    def click():
        if state["armed"]:
            button.after_cancel(state["job"])
            reset()
            action()
        else:
            state["armed"] = True
            button.setText("Click again to confirm")
            state["job"] = button.after(CONFIRM_MS, reset)
    button = theme.Button(parent, text, click, kind="danger")
    return button


@time_func
def setup(root, tk) -> list:
    page, body = theme.page(root)
    theme.header(body, "Settings")

    account = theme.card(body, "Account")
    account.pack(fill="x")
    theme.label(account, vars.email or "Not logged in", 14, "bold", anchor="w").pack(fill="x")
    countLabel = theme.label(account, "", 10, color=theme.MUTED, anchor="w")
    countLabel.pack(fill="x")

    def refreshCount():
        countLabel.configure(text=f"{len(getWorkouts())} workouts logged")
    refreshCount()

    # ---- change password ----
    oldVar, newVar1, newVar2 = tk.StringVar(), tk.StringVar(), tk.StringVar()
    passwordCard = theme.card(body, "Change password")
    passwordCard.pack(fill="x", pady=(12, 0))
    oldField = theme.field(passwordCard, "Current password", oldVar, show="•")
    oldField.pack(fill="x", pady=(0, 10))
    newFields = tk.Frame(passwordCard, bg=theme.SURFACE)
    newFields.pack(fill="x")
    newFields.grid_columnconfigure((0, 1), weight=1, uniform="pw")
    newField1 = theme.field(newFields, "New password", newVar1, show="•")
    newField1.grid(row=0, column=0, sticky="ew", padx=(0, 6))
    newField2 = theme.field(newFields, "Confirm new", newVar2, show="•")
    newField2.grid(row=0, column=1, sticky="ew", padx=(6, 0))
    passwordStatus = theme.status(passwordCard)

    def submitPassword(event=None):
        handlePasswordChange(oldVar, newVar1, newVar2, passwordStatus)
    theme.Button(passwordCard, "UPDATE PASSWORD", submitPassword).pack(fill="x", pady=(14, 0))
    passwordStatus.pack(fill="x", pady=(6, 0))
    for entryField in (oldField, newField1, newField2):
        entryField.entry.bind("<Return>", submitPassword)

    # ---- danger zone ----
    danger = theme.card(body, "Danger zone", accent=True)
    danger.pack(fill="x", pady=(12, 0))
    dangerStatus = theme.status(danger)
    theme.wrap(theme.label(danger, "These can't be undone.", 10, color=theme.MUTED, anchor="w", justify="left")).pack(fill="x", pady=(0, 10))
    buttons = tk.Frame(danger, bg=theme.SURFACE)
    buttons.pack(fill="x")
    buttons.grid_columnconfigure((0, 1), weight=1, uniform="danger")

    def wipeHistory():
        clearHistory()
        vars.index = 0
        refreshCount()
        theme.flash(dangerStatus, "Workout history cleared.", "success")

    def removeAccount():
        deleteAccount()
        vars.saveInfo()
        vars.email = ""
        vars.changeScreen(1)

    confirmButton(buttons, "Clear history", wipeHistory).grid(row=0, column=0, sticky="ew", padx=(0, 6))
    confirmButton(buttons, "Delete account", removeAccount).grid(row=0, column=1, sticky="ew", padx=(6, 0))
    dangerStatus.pack(fill="x", pady=(6, 0))
    return [page]


if __name__ == "__main__":
    theme.runStandalone(setup)
