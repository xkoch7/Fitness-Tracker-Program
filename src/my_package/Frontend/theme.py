"""Shared look and feel for every screen.

Red & black palette, fonts and a few small widget helpers built on plain
tkinter so every screen looks the same and stretches with the window.
"""
import re
import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageTk

import my_package.vars as vars

# ---- palette ----
BG = "#0b0b0b"          # window background
SURFACE = "#151515"     # cards
SURFACE_HI = "#1f1f1f"  # inputs / secondary buttons
HOVER = "#2a2a2a"
BORDER = "#2c2c2c"
RED = "#d90a0a"
RED_HOVER = "#ff2b2b"
RED_DARK = "#5c0606"
TEXT = "#f5f5f5"
MUTED = "#9a9a9a"
FAINT = "#555555"

GUTTER = 20        # minimum space between content and the window edge
MAX_WIDTH = 580    # content stops growing past this and stays centred
IMAGES = Path(__file__).parent / "Images"


def _pickFamily(*candidates):
    try:
        available = set(tkfont.families(vars.root))
    except Exception:
        return candidates[-1]
    return next((c for c in candidates if c in available), candidates[-1])


FAMILY = _pickFamily("Segoe UI", "Helvetica Neue", "Helvetica")
DISPLAY = _pickFamily("Segoe UI Black", "Arial Black", FAMILY)


def font(size, weight="normal", family=None):
    return (family or FAMILY, size, weight)


def apply(root):
    """Style the main window once at start up."""
    root.configure(bg=BG)
    root.grid_rowconfigure(0, weight=1)
    root.grid_columnconfigure(0, weight=1)
    try:
        root.iconphoto(True, logo(64))
    except Exception:
        pass


# ---- images ----
_images = {}


def _logoSource():
    # knock the white square out from behind the logo so it sits on the dark theme
    if "logoSource" not in _images:
        original = Image.open(IMAGES / "GymLogo.png").convert("RGB")
        small = original.resize((256, 256), Image.Resampling.LANCZOS)
        marker = (255, 0, 255)
        for corner in ((0, 0), (255, 0), (0, 255), (255, 255)):
            ImageDraw.floodfill(small, corner, marker, thresh=70)
        diff = ImageChops.difference(small, Image.new("RGB", small.size, marker)).convert("L")
        _images["logoSource"] = (original, diff.point(lambda v: 255 if v > 8 else 0))
    return _images["logoSource"]


def logo(size: int):
    key = ("logo", size)
    if key not in _images:
        original, mask = _logoSource()
        image = original.resize((size, size), Image.Resampling.LANCZOS)
        image.putalpha(mask.resize((size, size), Image.Resampling.BILINEAR))
        _images[key] = ImageTk.PhotoImage(image)
    return _images[key]


def homeIcon():
    # recolour the grey icon white so it shows up on black
    if "home" not in _images:
        grey = Image.open(IMAGES / "home.png").convert("L").resize((22, 22), Image.Resampling.LANCZOS)
        alpha = grey.point(lambda v: max(0, min(255, (230 - v) * 255 // 170)))
        icon = Image.new("RGBA", grey.size, TEXT)
        icon.putalpha(alpha)
        _images["home"] = ImageTk.PhotoImage(icon)
    return _images["home"]


# ---- layout ----
def page(root, maxWidth=MAX_WIDTH):
    """Full window frame plus a centred column that flexes up to maxWidth.

    The body fills the window when there is room and scrolls when the window
    is too short for it. Returns (page, body): destroy `page` to remove the
    screen, build inside `body`.
    """
    outer = tk.Frame(root, bg=BG)
    outer.grid(row=0, column=0, sticky="nsew")
    canvas = tk.Canvas(outer, bg=BG, highlightthickness=0, bd=0)
    canvas.pack(fill="both", expand=True)
    holder = tk.Frame(canvas, bg=BG)
    item = canvas.create_window(0, 0, window=holder, anchor="nw")
    body = tk.Frame(holder, bg=BG)
    body.pack(fill="both", expand=True, padx=GUTTER, pady=(0, GUTTER))
    scrollBar = tk.Frame(outer, bg=RED, width=4)
    state = {"pad": GUTTER, "size": None}

    def layout():
        if not canvas.winfo_exists():
            return
        width, height = canvas.winfo_width(), canvas.winfo_height()
        pad = max(GUTTER, (width - maxWidth) // 2)
        if pad != state["pad"]:
            state["pad"] = pad
            body.pack_configure(padx=pad)
        # stretch to the window, or grow past it (and scroll) when the content needs more room
        size = (width, max(height, holder.winfo_reqheight()))
        if size != state["size"]:
            state["size"] = size
            canvas.itemconfigure(item, width=size[0], height=size[1])
            canvas.configure(scrollregion=(0, 0) + size)
        top, bottom = canvas.yview()
        if bottom - top < 1:
            scrollBar.place(relx=1, x=-6, rely=top, relheight=bottom - top, anchor="ne")
        else:
            scrollBar.place_forget()

    def keepLaidOut():
        # content can change size at any time (messages, lists), so re-check a few times a second
        if canvas.winfo_exists():
            layout()
            canvas.after(150, keepLaidOut)

    def onWheel(event):
        if canvas.winfo_exists() and state["size"] and state["size"][1] > canvas.winfo_height():
            step = -1 if (event.num == 4 or event.delta > 0) else 1
            canvas.yview_scroll(step * 2, "units")
            layout()
    canvas.bind("<Configure>", lambda e: layout())
    for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
        root.bind_all(sequence, onWheel)
    keepLaidOut()
    return outer, body


def header(parent, title, home=True, back=None):
    bar = tk.Frame(parent, bg=BG)
    bar.pack(fill="x", pady=(18, 0))
    tk.Label(bar, text=title.upper(), font=font(18, "normal", DISPLAY), fg=TEXT, bg=BG).pack(side="left")
    if home:
        Button(bar, "Home", lambda: vars.changeScreen(3), kind="ghost", image=homeIcon(),
               compound="left", padx=10).pack(side="right")
    elif back:
        Button(bar, back[0], back[1], kind="ghost", padx=10).pack(side="right")
    tk.Frame(parent, bg=RED, height=3).pack(fill="x", pady=(10, 16))
    return bar


def card(parent, title=None, accent=False):
    frame = tk.Frame(parent, bg=SURFACE, padx=18, pady=14, highlightthickness=1,
                     highlightbackground=RED_DARK if accent else BORDER)
    if title:
        tk.Label(frame, text=title.upper(), font=font(9, "bold"), fg=RED_HOVER, bg=SURFACE).pack(anchor="w", pady=(0, 8))
    return frame


def label(parent, text="", size=11, weight="normal", color=TEXT, family=None, **kwargs):
    return tk.Label(parent, text=text, font=font(size, weight, family), fg=color, bg=parent.cget("bg"), **kwargs)


def wrap(widget, margin=0):
    """Keep a label's text wrapped to the width of its parent as the window resizes."""
    parent = widget.master
    # leave room for the parent's own padding / border (cards are padded)
    margin += 2 * (int(str(parent.cget("padx"))) + int(str(parent.cget("highlightthickness"))))
    parent.bind("<Configure>", lambda e: widget.configure(wraplength=max(80, e.width - margin)), add="+")
    return widget


def status(parent):
    """Reserved line for error / success messages (see flash)."""
    return wrap(label(parent, "", 10, "bold", RED_HOVER, justify="center"))


def flash(widget, text, kind="error", ms=3000):
    colours = {"error": RED_HOVER, "success": TEXT, "info": MUTED}
    widget.configure(text=("✔  " if kind == "success" else "") + text, fg=colours[kind])
    previous = getattr(widget, "flashJob", None)
    if previous:
        widget.after_cancel(previous)

    def clear():
        if widget.winfo_exists():
            widget.configure(text="")
    widget.flashJob = widget.after(ms, clear)


def divider(parent, pady=12):
    tk.Frame(parent, bg=BORDER, height=1).pack(fill="x", pady=pady)


# ---- widgets ----
class Button(tk.Label):
    """Flat, hoverable button (a Label so the colours work on every OS)."""
    STYLES = {
        # kind: (background, text, hover background, hover text) - None = parent background
        "primary": (RED, "white", RED_HOVER, "white"),
        "secondary": (SURFACE_HI, TEXT, HOVER, TEXT),
        "ghost": (None, MUTED, None, TEXT),
        "danger": (SURFACE_HI, RED_HOVER, RED_DARK, "white"),
    }

    def __init__(self, parent, text, command, kind="primary", size=11, pady=10, padx=16, **kwargs):
        bg, fg, hoverBg, hoverFg = self.STYLES[kind]
        bg = bg or parent.cget("bg")
        self.colours = (bg, fg, hoverBg or bg, hoverFg)
        self.command = command
        self.enabled = True
        super().__init__(parent, text=text, bg=bg, fg=fg, font=font(size, "bold"), padx=padx, pady=pady,
                         cursor="hand2", takefocus=1, highlightthickness=1, highlightbackground=bg,
                         highlightcolor=RED_HOVER, **kwargs)
        self.bind("<Enter>", lambda e: self.paint(hover=True))
        self.bind("<Leave>", lambda e: self.paint(hover=False))
        self.bind("<ButtonRelease-1>", self.click)
        self.bind("<Return>", self.click)
        self.bind("<space>", self.click)

    def paint(self, hover):
        bg, fg, hoverBg, hoverFg = self.colours
        if not self.enabled:
            self.configure(bg=bg, fg=FAINT, highlightbackground=bg)
        elif hover:
            self.configure(bg=hoverBg, fg=hoverFg, highlightbackground=hoverBg)
        else:
            self.configure(bg=bg, fg=fg, highlightbackground=bg)

    def click(self, event=None):
        if self.enabled and self.command:
            self.command()

    def setText(self, text):
        self.configure(text=text)

    def setEnabled(self, enabled):
        self.enabled = enabled
        self.configure(cursor="hand2" if enabled else "arrow")
        self.paint(hover=False)


class Tile(tk.Frame):
    """Large menu button with a title and a short description."""

    def __init__(self, parent, title, subtitle, command, number=""):
        super().__init__(parent, bg=SURFACE, highlightthickness=1, highlightbackground=BORDER, cursor="hand2")
        self.command = command
        self.accent = tk.Frame(self, bg=RED, width=4)
        self.accent.pack(side="left", fill="y")
        inner = tk.Frame(self, bg=SURFACE, padx=14, pady=14)
        inner.pack(side="left", fill="both", expand=True)
        # text sits at the bottom however tall the tile gets, big faded number at the top
        # (packed last so it's the first thing squeezed if the tile gets short)
        self.subtitle = wrap(tk.Label(inner, text=subtitle, font=font(9), fg=MUTED, bg=SURFACE, anchor="w",
                                      justify="left"))
        self.subtitle.pack(fill="x", side="bottom", pady=(2, 0))
        self.title = tk.Label(inner, text=title, font=font(13, "bold"), fg=TEXT, bg=SURFACE, anchor="w")
        self.title.pack(fill="x", side="bottom")
        self.number = tk.Label(inner, text=number, font=font(26, "normal", DISPLAY), fg=RED_DARK, bg=SURFACE, anchor="w")
        self.number.pack(fill="x", side="top")
        self.parts = (self, inner, self.number, self.title, self.subtitle)
        for part in self.parts:
            part.bind("<Enter>", lambda e: self.paint(True))
            part.bind("<Leave>", lambda e: self.paint(False))
            part.bind("<ButtonRelease-1>", lambda e: self.command())

    def paint(self, hover):
        colour = SURFACE_HI if hover else SURFACE
        for part in self.parts:
            part.configure(bg=colour)
        self.configure(highlightbackground=RED if hover else BORDER)
        self.accent.configure(bg=RED_HOVER if hover else RED)
        self.number.configure(fg=RED if hover else RED_DARK)


def _isNumber(text):
    return text == "" or re.fullmatch(r"\d{0,6}(\.\d{0,2})?", text) is not None


def field(parent, text, variable, show="", numeric=False):
    """Label + styled entry. Returns the container; the entry is container.entry."""
    container = tk.Frame(parent, bg=parent.cget("bg"))
    tk.Label(container, text=text.upper(), font=font(8, "bold"), fg=MUTED, bg=container.cget("bg")).pack(anchor="w", pady=(0, 4))
    box = tk.Frame(container, bg=SURFACE_HI, highlightthickness=1, highlightbackground=BORDER)
    box.pack(fill="x")
    entry = tk.Entry(box, textvariable=variable, show=show, bg=SURFACE_HI, fg=TEXT, insertbackground=TEXT,
                     relief="flat", bd=0, highlightthickness=0, font=font(11), width=6)
    entry.pack(side="left", fill="x", expand=True, padx=10, ipady=7)
    entry.bind("<FocusIn>", lambda e: box.configure(highlightbackground=RED), add="+")
    entry.bind("<FocusOut>", lambda e: box.configure(highlightbackground=BORDER), add="+")
    box.bind("<Button-1>", lambda e: entry.focus_set())
    if numeric:
        entry.configure(validate="key", validatecommand=(entry.register(_isNumber), "%P"))
    if show:
        toggle = tk.Label(box, text="SHOW", font=font(8, "bold"), fg=MUTED, bg=SURFACE_HI, cursor="hand2", padx=10)
        toggle.pack(side="right")

        def flip(event):
            hidden = entry.cget("show") != ""
            entry.configure(show="" if hidden else show)
            toggle.configure(text="HIDE" if hidden else "SHOW")
        toggle.bind("<Button-1>", flip)
    container.entry = entry
    return container


class Dropdown(tk.Frame):
    """Styled replacement for tk.OptionMenu that shows the variable and opens a menu."""

    def __init__(self, parent, variable, options):
        super().__init__(parent, bg=SURFACE_HI, highlightthickness=1, highlightbackground=BORDER,
                         highlightcolor=RED, cursor="hand2", takefocus=1)
        self.variable = variable
        self.value = tk.Label(self, textvariable=variable, font=font(11), bg=SURFACE_HI, fg=TEXT, anchor="w",
                              padx=12, pady=8)
        self.value.pack(side="left", fill="x", expand=True)
        self.arrow = tk.Label(self, text="▾", font=font(12, "bold"), bg=SURFACE_HI, fg=RED_HOVER, padx=12)
        self.arrow.pack(side="right")
        self.menu = tk.Menu(self, tearoff=0, bg=SURFACE_HI, fg=TEXT, activebackground=RED, activeforeground="white",
                            bd=0, font=font(11))
        self.setOptions(options)
        for part in (self, self.value, self.arrow):
            part.bind("<Button-1>", self.open)
            part.bind("<Enter>", lambda e: self.configure(highlightbackground=RED))
            part.bind("<Leave>", lambda e: self.configure(highlightbackground=BORDER))
        self.bind("<Return>", self.open)
        self.bind("<space>", self.open)
        variable.trace_add("write", lambda *a: self.recolour())
        self.recolour()

    def setOptions(self, options):
        self.menu.delete(0, "end")
        for option in options:
            self.menu.add_command(label=option, command=lambda v=option: self.variable.set(v))

    def recolour(self):
        if self.winfo_exists():
            # placeholder text ("Select ...") is shown muted
            self.value.configure(fg=MUTED if self.variable.get().startswith("Select") else TEXT)

    def open(self, event=None):
        self.menu.tk_popup(self.winfo_rootx(), self.winfo_rooty() + self.winfo_height())
        return "break"


def runStandalone(setup):
    """Lets each screen file be run by itself for testing / viewing."""
    apply(vars.root)
    setup(vars.root, tk)
    vars.root.mainloop()
