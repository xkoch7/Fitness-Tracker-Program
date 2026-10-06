import sys
import os
if __name__ == "__main__":
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
import my_package.vars as vars  # noqa: E402
from my_package.Backend.Utils import accountExists, createAcc, time_func  # noqa: E402
from my_package.Frontend import theme  # noqa: E402


# function that handles the creation of an account so a user can sign up for program
@time_func
def handleAcc(emailVar, passVar1, passVar2, statusLabel) -> bool:
    email = emailVar.get().strip()
    password = passVar1.get()
    if not email or not password:
        theme.flash(statusLabel, "Please fill out email and password.")
        return False
    if " " in email:
        theme.flash(statusLabel, "Email can't contain spaces.")
        return False
    if password != passVar2.get():
        theme.flash(statusLabel, "Passwords do not match, please try again.")
        return False
    if accountExists(email):
        theme.flash(statusLabel, "An account with that email already exists.")
        return False

    createAcc(email, password)
    # log the new user straight in
    vars.email = email
    vars.index = 0
    vars.changeScreen(3)  # Move to home screen after account creation
    return True


def backToLogin():
    vars.changeScreen(1)  # Move to login screen


@time_func
def setup(root, tk) -> list:
    page, body = theme.page(root, maxWidth=460)
    emailVar = tk.StringVar()
    passVar1 = tk.StringVar()
    passVar2 = tk.StringVar()
    theme.header(body, "Create Account", home=False, back=("← Back to Login", backToLogin))

    intro = theme.wrap(theme.label(body, "Start tracking your lifts, your history and your progress.",
                                   11, color=theme.MUTED, justify="left", anchor="w"))
    intro.pack(fill="x", pady=(0, 14))

    form = theme.card(body)
    form.pack(fill="x")
    emailField = theme.field(form, "Email", emailVar)
    emailField.pack(fill="x", pady=(0, 12))
    passField1 = theme.field(form, "Password", passVar1, show="•")
    passField1.pack(fill="x", pady=(0, 12))
    passField2 = theme.field(form, "Confirm password", passVar2, show="•")
    passField2.pack(fill="x", pady=(0, 16))
    statusLabel = theme.status(form)

    def create(event=None):
        handleAcc(emailVar, passVar1, passVar2, statusLabel)
    createAccBtn = theme.Button(form, "CREATE ACCOUNT", create)
    createAccBtn.pack(fill="x")
    statusLabel.pack(fill="x", pady=(8, 0))

    emailField.entry.bind("<Return>", lambda e: passField1.entry.focus_set())
    passField1.entry.bind("<Return>", lambda e: passField2.entry.focus_set())
    passField2.entry.bind("<Return>", create)
    emailField.entry.focus_set()
    return [page]


if __name__ == "__main__":
    theme.runStandalone(setup)
