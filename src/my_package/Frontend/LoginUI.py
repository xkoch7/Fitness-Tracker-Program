import sys
import os
if __name__ == "__main__":
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
import my_package.vars as vars  # noqa: E402
from my_package.Backend.Utils import getInfo, time_func  # noqa: E402
from my_package.Frontend import theme  # noqa: E402


# function to check if inputed email matches the saved list along with the cooresponding password
# if not correct asks user to try again or create account
@time_func
def handleLogin(email_var, pass_var, statusLabel) -> bool:
    email = email_var.get().strip()
    password = pass_var.get()
    if not email or not password:
        theme.flash(statusLabel, "Please enter both email and password.")
        return False

    # verify login info
    if getInfo(email, password):
        vars.email = email
        vars.index = 0
        vars.changeScreen(3)  # Move to HomeScreen
        return True

    theme.flash(statusLabel, "Invalid email or password. Please try again.")
    return False


def createAccScreen():
    vars.changeScreen(2)  # Move to create account screen


# setup function to display all buttons and labels and make program functional
# returns list of widgets that get deleted on screen change
@time_func
def setup(root, tk) -> list:
    page, body = theme.page(root, maxWidth=460)
    emailVar = tk.StringVar()
    passVar = tk.StringVar()

    # logo grows / shrinks with the window
    imageLabel = tk.Label(body, bg=theme.BG)
    imageLabel.pack(pady=(24, 4))

    def resizeLogo(event):
        size = max(140, min(260, int(min(event.width * 0.6, event.height * 0.3)) // 20 * 20))
        if getattr(imageLabel, "size", None) != size:
            imageLabel.size = size
            imageLabel.configure(image=theme.logo(size))
    page.bind("<Configure>", resizeLogo, add="+")

    infoLabel = theme.wrap(theme.label(body, "Welcome to T&X Fitness! Please log in or create an account to continue.",
                                       11, color=theme.MUTED, justify="center"))
    infoLabel.pack(fill="x", pady=(0, 16))

    form = theme.card(body)
    form.pack(fill="x")
    emailField = theme.field(form, "Email", emailVar)
    emailField.pack(fill="x", pady=(0, 12))
    passField = theme.field(form, "Password", passVar, show="•")
    passField.pack(fill="x", pady=(0, 16))
    statusLabel = theme.status(form)

    def login(event=None):
        handleLogin(emailVar, passVar, statusLabel)
    loginBtn = theme.Button(form, "LOG IN", login)
    loginBtn.pack(fill="x")
    statusLabel.pack(fill="x", pady=(8, 0))

    emailField.entry.bind("<Return>", lambda e: passField.entry.focus_set())
    passField.entry.bind("<Return>", login)
    emailField.entry.focus_set()

    newHere = theme.label(body, "New here?", 10, color=theme.MUTED)
    newHere.pack(pady=(18, 6))
    createAccBtn = theme.Button(body, "CREATE ACCOUNT", createAccScreen, kind="secondary")
    createAccBtn.pack(fill="x")
    return [page]


if __name__ == "__main__":
    theme.runStandalone(setup)
