import sys
import os
if __name__ == "__main__":
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
import my_package.vars as vars  # noqa: E402
from my_package.Backend.Utils import time_func  # noqa: E402
from my_package.Frontend import theme  # noqa: E402

# (upper limit, name, colour) - shades of red from light to dark-ish so it stays on theme
CATEGORIES = [
    (18.5, "Underweight", "#8a8a8a"),
    (25, "Healthy weight", "#f5f5f5"),
    (30, "Overweight", "#ff5a4f"),
    (None, "Obese", "#d90a0a"),
]
GAUGE_MIN, GAUGE_MAX = 12, 40


@time_func
def calculateBMI(height, weight):
    # height in inches, weight in lbs
    if height <= 0 or weight <= 0:
        return None
    bmi_value = 703 * (weight / (height**2))
    return round(bmi_value, 2)


def bmiCategory(bmi):
    for limit, name, colour in CATEGORIES:
        if limit is None or bmi < limit:
            return name, colour


def openHomeScreen():
    vars.changeScreen(3)


def drawGauge(canvas, bmi):
    canvas.delete("all")
    width = canvas.winfo_width()
    if width < 10:
        return
    barTop, barBottom = 14, 26

    def x(value):
        return (min(max(value, GAUGE_MIN), GAUGE_MAX) - GAUGE_MIN) / (GAUGE_MAX - GAUGE_MIN) * width

    start = GAUGE_MIN
    for limit, name, colour in CATEGORIES:
        end = limit or GAUGE_MAX
        canvas.create_rectangle(x(start), barTop, x(end), barBottom, fill=colour, width=0)
        if limit:
            canvas.create_text(x(end), barBottom + 10, text=str(limit), fill=theme.MUTED, font=theme.font(8))
        start = end
    if bmi is not None:
        pointer = x(bmi)
        canvas.create_polygon(pointer - 7, 0, pointer + 7, 0, pointer, barTop - 1, fill="white", outline="")
        canvas.create_line(pointer, barTop, pointer, barBottom, fill=theme.BG, width=2)


@time_func
def setup(root, tk) -> list:
    page, body = theme.page(root)
    theme.header(body, "BMI Calculator")
    weight_var = tk.StringVar()
    height_var = tk.StringVar()

    disclaimer = theme.card(body, accent=True)
    disclaimer.pack(fill="x", pady=(0, 12))
    theme.wrap(theme.label(disclaimer, "DISCLAIMER: BMI is a rough guide only. For accurate health info, PLEASE speak to your doctor.",
                           10, color=theme.MUTED, justify="left", anchor="w")).pack(fill="x")

    form = theme.card(body, "Your numbers")
    form.pack(fill="x")
    inputs = tk.Frame(form, bg=theme.SURFACE)
    inputs.pack(fill="x")
    inputs.grid_columnconfigure((0, 1), weight=1, uniform="bmi")
    weightField = theme.field(inputs, "Weight (lbs)", weight_var, numeric=True)
    weightField.grid(row=0, column=0, sticky="ew", padx=(0, 6))
    heightField = theme.field(inputs, "Height (inches)", height_var, numeric=True)
    heightField.grid(row=0, column=1, sticky="ew", padx=(6, 0))
    statusLabel = theme.status(form)

    result = theme.card(body, "Result")
    bmiLabel = theme.label(result, "--", 40, family=theme.DISPLAY, anchor="w")
    bmiLabel.pack(fill="x")
    categoryLabel = theme.label(result, "Enter your weight and height above", 12, "bold", theme.MUTED, anchor="w")
    categoryLabel.pack(fill="x", pady=(0, 12))
    gauge = tk.Canvas(result, height=44, bg=theme.SURFACE, highlightthickness=0)
    gauge.pack(fill="x")
    gauge.bmi = None
    gauge.bind("<Configure>", lambda e: drawGauge(gauge, gauge.bmi))

    def showBMI(event=None):
        try:
            weight = float(weight_var.get())
            height = float(height_var.get())
        except ValueError:
            theme.flash(statusLabel, "Please enter numbers for both weight and height.")
            return
        bmi = calculateBMI(height, weight)
        if bmi is None:
            theme.flash(statusLabel, "Height/Weight must be greater than zero.")
            return
        name, colour = bmiCategory(bmi)
        bmiLabel.configure(text=f"{bmi:.1f}")
        categoryLabel.configure(text=name, fg=colour)
        gauge.bmi = bmi
        drawGauge(gauge, bmi)

    calculate_btn = theme.Button(form, "CALCULATE BMI", showBMI)
    calculate_btn.pack(fill="x", pady=(16, 0))
    statusLabel.pack(fill="x", pady=(6, 0))
    result.pack(fill="x", pady=(12, 0))
    weightField.entry.bind("<Return>", lambda e: heightField.entry.focus_set())
    heightField.entry.bind("<Return>", showBMI)
    weightField.entry.focus_set()
    return [page]


if __name__ == "__main__":
    theme.runStandalone(setup)
