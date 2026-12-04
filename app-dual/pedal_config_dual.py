# SPDX-License-Identifier: MIT  (c) 2026 savethechicken - see LICENSE-CODE
"""
Pedal Config Dual - changes which keys the dual-PC foot pedal sends.

For the Pico 2 W pedal running the Arduino firmware (FootPedalDual.ino):
each pedal sends one key (or combo) to the USB computer and one to the
Bluetooth computer. The original CircuitPython pedal uses Pedal Config instead.

How it works, in one picture:
    [this app]  --- USB serial port --->  [Pico]
       sends {"cmd": "set", "keys": ...}     saves keys in its memory
       receives {"event": "press", ...}      lights up the pedal on screen

Needs: Python 3.9+ and pyserial  (py -m pip install pyserial)
Run:   py pedal_config_dual.py
"""

import json
import os
import time
import tkinter as tk
from tkinter import ttk, messagebox

import serial                         # pyserial: talks to serial (COM) ports
from serial.tools import list_ports   # lists the COM ports on this computer

APP_TITLE = "Pedal Config Dual"
PEDAL_VIDS = (0x2E8A,)                # USB vendor ID used by Raspberry Pi boards

# Dark mode, remembered between runs in a small JSON file next to the app data.
SETTINGS_FILE = os.path.join(
    os.environ.get("APPDATA") or os.path.expanduser("~"),
    "Pedal Config Dual", "settings.json")

DARK = {
    "bg": "#1e1e1e", "surface": "#2d2d2d", "fg": "#e6e6e6",
    "muted": "#9aa0a6", "select": "#3c6e9e",
}
LIGHT = {
    "bg": "#f0f0f0", "surface": "#ffffff", "fg": "#000000",
    "muted": "#555555", "select": "#cde4ff",
}


def load_settings():
    """Read settings.json. A missing or broken file just means defaults."""
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as fh:
            settings = json.load(fh)
        if isinstance(settings, dict):
            return settings
    except (OSError, ValueError):
        pass
    return {}


def save_settings(settings):
    try:
        os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
        with open(SETTINGS_FILE, "w", encoding="utf-8") as fh:
            json.dump(settings, fh)
    except OSError:
        pass                      # appearance is a nice-to-have, not essential


def apply_theme(root, dark, style=None):
    """Recolor every ttk widget. Safe to call repeatedly while the app runs."""
    p = DARK if dark else LIGHT
    style = style or ttk.Style()
    style.theme_use("clam")       # "clam" allows custom colors on Windows
    style.configure(".", background=p["bg"], foreground=p["fg"],
                    fieldbackground=p["surface"], selectbackground=p["select"],
                    selectforeground=p["fg"], troughcolor=p["surface"],
                    bordercolor=p["muted"], lightcolor=p["surface"],
                    darkcolor=p["bg"])
    style.configure("TFrame", background=p["bg"])
    style.configure("TLabelFrame", background=p["bg"], foreground=p["fg"])
    style.configure("TLabel", background=p["bg"], foreground=p["fg"])
    style.configure("TButton", background=p["surface"], foreground=p["fg"])
    style.map("TButton", background=[("active", p["select"])])
    style.configure("TCheckbutton", background=p["bg"], foreground=p["fg"])
    style.configure("TCombobox", fieldbackground=p["surface"],
                    foreground=p["fg"], background=p["surface"],
                    arrowcolor=p["fg"])
    style.map("TCombobox",
              fieldbackground=[("readonly", p["surface"]), ("disabled", p["bg"])],
              foreground=[("readonly", p["fg"]), ("disabled", p["muted"])],
              background=[("readonly", p["surface"]), ("active", p["select"])],
              selectbackground=[("readonly", p["surface"]), ("!focus", p["surface"])],
              selectforeground=[("readonly", p["fg"]), ("!focus", p["fg"])],
              arrowcolor=[("disabled", p["muted"])])
    root.option_add("*TCombobox*Listbox.background", p["surface"])
    root.option_add("*TCombobox*Listbox.foreground", p["fg"])
    root.option_add("*TCombobox*Listbox.selectBackground", p["select"])
    root.option_add("*TCombobox*Listbox.selectForeground", p["fg"])
    root.configure(bg=p["bg"])

# Modifier keys: (label shown in the app, key name sent to the Pico)
MODIFIERS = [("Ctrl", "CONTROL"), ("Shift", "SHIFT"), ("Alt", "ALT"), ("Win", "GUI")]
MODIFIER_NAMES = {name for _, name in MODIFIERS}

NONE_LABEL = "(none)"

# Main keys you can pick: (label shown in the app, key name sent to the Pico).
# The names are the same ones both pedal firmwares understand.
KEY_CHOICES = (
    [(f"F{n}", f"F{n}") for n in range(13, 25)]             # F13-F24: never clash with typing
    # These numpad keys always send the same thing, whatever Num Lock is set to
    + [("Numpad /", "KEYPAD_FORWARD_SLASH"), ("Numpad *", "KEYPAD_ASTERISK"),
       ("Numpad -", "KEYPAD_MINUS"), ("Numpad +", "KEYPAD_PLUS"),
       ("Numpad Enter", "KEYPAD_ENTER")]
    + [(f"F{n}", f"F{n}") for n in range(1, 13)]
    + [(chr(c), chr(c)) for c in range(ord("A"), ord("Z") + 1)]
    + [(d, w) for d, w in
       [("1", "ONE"), ("2", "TWO"), ("3", "THREE"), ("4", "FOUR"), ("5", "FIVE"),
        ("6", "SIX"), ("7", "SEVEN"), ("8", "EIGHT"), ("9", "NINE"), ("0", "ZERO")]]
    + [("Space", "SPACEBAR"), ("Enter", "ENTER"), ("Esc", "ESCAPE"), ("Tab", "TAB"),
       ("Backspace", "BACKSPACE"), ("Delete", "DELETE"), ("Insert", "INSERT"),
       ("Home", "HOME"), ("End", "END"), ("Page Up", "PAGE_UP"), ("Page Down", "PAGE_DOWN"),
       ("Up arrow", "UP_ARROW"), ("Down arrow", "DOWN_ARROW"),
       ("Left arrow", "LEFT_ARROW"), ("Right arrow", "RIGHT_ARROW"),
       ("Print Screen", "PRINT_SCREEN"), ("Pause", "PAUSE"), ("Scroll Lock", "SCROLL_LOCK")]
    # Numpad 0-9 and . depend on Num Lock: with it OFF, Numpad 1 acts as End,
    # Numpad 8 as Up arrow, and so on. Kept last and labelled so they're not picked by accident.
    + [(f"Numpad {d} (needs Num Lock)", f"KEYPAD_{w}") for d, w in
       [("0", "ZERO"), ("1", "ONE"), ("2", "TWO"), ("3", "THREE"), ("4", "FOUR"),
        ("5", "FIVE"), ("6", "SIX"), ("7", "SEVEN"), ("8", "EIGHT"), ("9", "NINE")]]
    + [("Numpad . (needs Num Lock)", "KEYPAD_PERIOD")]
)
LABEL_TO_NAME = dict(KEY_CHOICES)
NAME_TO_LABEL = {name: label for label, name in KEY_CHOICES}

# What each output is called on screen
OUTPUTS = ["usb", "bt"]
OUTPUT_TITLES = {"usb": "USB computer", "bt": "Bluetooth computer"}


# ---------------------------------------------------------------------------
# Helpers that don't touch the screen (easy to test on their own)
# ---------------------------------------------------------------------------

def split_combo(combo):
    """["CONTROL", "SHIFT", "F13"] -> ({"CONTROL", "SHIFT"}, "F13")"""
    modifiers = {name for name in combo if name in MODIFIER_NAMES}
    main = next((name for name in combo if name not in MODIFIER_NAMES), "")
    return modifiers, main


def build_combo(modifiers, main):
    """The reverse of split_combo. Modifiers go first, in a fixed order."""
    combo = [name for _, name in MODIFIERS if name in modifiers]
    if main:
        combo.append(main)
    return combo


def describe(combo):
    """["CONTROL", "F13"] -> "Ctrl + F13" (for messages to the user)."""
    if not combo:
        return "nothing"
    labels = dict((name, label) for label, name in MODIFIERS)
    labels.update(NAME_TO_LABEL)
    return " + ".join(labels.get(name, name) for name in combo)


# ---------------------------------------------------------------------------
# Talking to the pedal
# ---------------------------------------------------------------------------

class PedalLink:
    """Wraps one open serial port and speaks the pedal's JSON-lines language."""

    def __init__(self, port_name):
        # timeout=0: read() returns right away with whatever has arrived
        # write_timeout: never freeze on a port that won't accept data
        self.port = serial.Serial(port_name, 115200, timeout=0, write_timeout=1)
        self.port_name = port_name
        self.buffer = b""
        self.events = []          # pedal press/release events seen while waiting

    def close(self):
        self.port.close()

    def send(self, message):
        self.port.write((json.dumps(message) + "\n").encode())

    def read_lines(self):
        """Return any complete JSON messages that have arrived."""
        self.buffer += self.port.read(self.port.in_waiting or 1)
        messages = []
        while b"\n" in self.buffer:
            line, self.buffer = self.buffer.split(b"\n", 1)
            try:
                messages.append(json.loads(line.decode().strip()))
            except (ValueError, UnicodeError):
                pass              # not a message for us - ignore it
        return messages

    def request(self, message, wait=1.5):
        """Send a command and wait for its reply (an answer with "ok" in it)."""
        self.send(message)
        deadline = time.time() + wait
        while time.time() < deadline:
            for reply in self.read_lines():
                if "event" in reply:
                    self.events.append(reply)   # save it for the screen
                elif "ok" in reply:
                    return reply
            time.sleep(0.02)
        raise TimeoutError("The pedal didn't answer.")


def find_pedal():
    """Try each serial port and return (PedalLink, hello reply) for the pedal."""
    ports = list(list_ports.comports())
    # Check Pico ports first - like checking the most likely drawer first
    ports.sort(key=lambda p: p.vid not in PEDAL_VIDS)
    for info in ports:
        try:
            link = PedalLink(info.device)
        except (serial.SerialException, OSError):
            continue              # port busy or not openable - skip it
        try:
            reply = link.request({"cmd": "hello"}, wait=0.8)
            if reply.get("device") == "foot-pedal":
                return link, reply
        except (TimeoutError, serial.SerialException, OSError):
            pass                  # (pyserial's write timeout is a SerialException too)
        link.close()
    return None, None


# ---------------------------------------------------------------------------
# The window
# ---------------------------------------------------------------------------

class KeyPicker:
    """Modifier checkboxes + a key list, for one pedal and one computer."""

    def __init__(self, parent, title, allow_none):
        self.frame = ttk.Frame(parent)
        self.frame.pack(fill="x", pady=(6, 0))
        ttk.Label(self.frame, text=title, font=("Segoe UI", 9, "bold")).pack(anchor="w")

        mods = ttk.Frame(self.frame)
        mods.pack(anchor="w")
        self.mod_vars = {}
        for label, name in MODIFIERS:
            var = tk.BooleanVar()
            ttk.Checkbutton(mods, text=label, variable=var).pack(side="left")
            self.mod_vars[name] = var

        choices = ([NONE_LABEL] if allow_none else []) + [label for label, _ in KEY_CHOICES]
        self.key_var = tk.StringVar(value=NONE_LABEL if allow_none else "")
        ttk.Combobox(self.frame, textvariable=self.key_var, values=choices,
                     state="readonly", width=24).pack(anchor="w", pady=(2, 0))

    def set_combo(self, combo):
        modifiers, main = split_combo(combo)
        for name, var in self.mod_vars.items():
            var.set(name in modifiers)
        self.key_var.set(NAME_TO_LABEL.get(main, main) if main else NONE_LABEL)

    def get_combo(self):
        """Returns (combo, problem). problem is a message if something's wrong."""
        modifiers = {name for name, var in self.mod_vars.items() if var.get()}
        label = self.key_var.get()
        main = "" if label in ("", NONE_LABEL) else LABEL_TO_NAME.get(label, label)
        if modifiers and not main:
            return None, "has Ctrl/Shift/Alt/Win ticked but no key picked"
        return build_combo(modifiers, main), None


class PedalPanel:
    """One pedal: a light that shows presses, plus a KeyPicker per computer."""

    def __init__(self, parent, name, column):
        self.name = name
        self.frame = ttk.LabelFrame(parent, text=f" {name} ", padding=12)
        self.frame.grid(row=0, column=column, padx=8, sticky="n")

        self.idle_color = "#555"
        self.light = tk.Canvas(self.frame, width=26, height=26, highlightthickness=0)
        self.dot = self.light.create_oval(3, 3, 23, 23, fill=self.idle_color, outline="")
        self.light.pack()

        # One picker per computer; either one can be "(none)"
        self.pickers = {}
        for out in OUTPUTS:
            self.pickers[out] = KeyPicker(self.frame, OUTPUT_TITLES[out], allow_none=True)

    def set_theme(self, dark):
        """Match the pedal indicator's canvas to the rest of the window."""
        p = DARK if dark else LIGHT
        self.light.configure(bg=p["bg"])
        self.light.itemconfigure(self.dot, fill=self.idle_color)

    def set_lit(self, on):
        self.light.itemconfigure(self.dot, fill="#2ecc71" if on else self.idle_color)


class App:
    def __init__(self, root):
        self.root = root
        self.link = None
        self.hello = {}
        self.panels = []
        self.reconnect_tries = 0

        self.settings = load_settings()
        self.dark = bool(self.settings.get("dark_mode", False))
        self.style = ttk.Style()
        apply_theme(root, self.dark, self.style)

        root.title(APP_TITLE)
        root.resizable(False, False)

        top = ttk.Frame(root, padding=10)
        top.pack(fill="x")
        ttk.Button(top, text="Connect", command=self.connect).pack(side="left")
        self.save_button = ttk.Button(top, text="Save to Pedal", command=self.save,
                                      state="disabled")
        self.save_button.pack(side="left", padx=6)
        self.reload_button = ttk.Button(top, text="Reload", command=self.reload,
                                        state="disabled")
        self.reload_button.pack(side="left")
        self.dark_var = tk.BooleanVar(value=self.dark)
        ttk.Checkbutton(top, text="Dark mode", variable=self.dark_var,
                        command=self.toggle_theme).pack(side="left", padx=(12, 0))
        self.version_label = ttk.Label(top, text="", foreground="#888")
        self.version_label.pack(side="right")

        self.pedal_area = ttk.Frame(root, padding=(10, 0, 10, 4))
        self.pedal_area.pack()

        # Bluetooth controls - only shown for version 2 pedals
        self.bt_area = ttk.LabelFrame(root, text=" Bluetooth ", padding=10)
        self.bt_name_var = tk.StringVar()
        row = ttk.Frame(self.bt_area)
        row.pack(fill="x")
        self.bt_idle_color = "#555"
        self.bt_light = tk.Canvas(row, width=16, height=16, highlightthickness=0)
        self.bt_dot = self.bt_light.create_oval(2, 2, 14, 14, fill=self.bt_idle_color, outline="")
        self.bt_light.pack(side="left")
        self.bt_status = ttk.Label(row, text="Unknown", width=14)
        self.bt_status.pack(side="left", padx=(4, 12))
        ttk.Label(row, text="Name:").pack(side="left")
        ttk.Entry(row, textvariable=self.bt_name_var, width=22).pack(side="left", padx=4)
        ttk.Button(row, text="Rename", command=self.rename).pack(side="left")
        ttk.Button(row, text="Forget Pairings", command=self.forget_pairings).pack(
            side="left", padx=(12, 0))
        self.tip_label = ttk.Label(self.bt_area, foreground="#888",
                                   text="Tip: many games ignore F13-F24. Numpad / * - + Enter work well "
                                        "for the Bluetooth computer.")
        self.tip_label.pack(anchor="w", pady=(6, 0))

        self.bt_area.pack(fill="x", padx=18, pady=(0, 10))   # under the pedals

        self.apply_widget_themes()

        self.status = tk.StringVar(value="Plug in the pedal, then click Connect.")
        ttk.Label(root, textvariable=self.status, relief="sunken",
                  padding=(8, 4)).pack(fill="x", side="bottom")

        root.protocol("WM_DELETE_WINDOW", self.quit)
        root.after(200, self.connect)          # try once at start-up
        root.after(50, self.poll)              # listen for pedal presses
        root.after(3000, self.check_bluetooth) # keep the Bluetooth light current

    # ---- connecting -------------------------------------------------------
    def connect(self):
        self.disconnect()
        self.status.set("Looking for the pedal...")
        self.root.update_idletasks()           # repaint before the search
        link, hello = find_pedal()
        if link is None:
            self.status.set("No pedal found. Is it plugged in? (Close Thonny or the "
                            "Arduino Serial Monitor if either is open.)")
            return False
        if "bt" not in hello.get("outputs", []):   # the original CircuitPython pedal
            link.close()
            self.status.set("This is the original (CircuitPython) pedal. "
                            "Use Pedal Config instead.")
            return False
        self.link = link
        self.hello = hello
        self.build_panels(hello["pedals"])
        self.save_button.config(state="normal")
        self.reload_button.config(state="normal")
        version = hello.get("version", 1)
        self.version_label.config(text=f"Pedal firmware v{version}")
        self.reload()
        return True

    def disconnect(self):
        if self.link:
            try:
                self.link.close()
            except (serial.SerialException, OSError):
                pass
        self.link = None
        self.save_button.config(state="disabled")
        self.reload_button.config(state="disabled")

    def build_panels(self, names):
        for child in self.pedal_area.winfo_children():
            child.destroy()
        self.panels = [PedalPanel(self.pedal_area, name, i)
                       for i, name in enumerate(names)]
        self.apply_panel_themes()

    def apply_panel_themes(self):
        for panel in self.panels:
            panel.set_theme(self.dark)

    def apply_widget_themes(self):
        p = DARK if self.dark else LIGHT
        self.version_label.configure(foreground=p["muted"])
        self.tip_label.configure(foreground=p["muted"])
        self.bt_light.configure(bg=p["bg"])
        self.show_bluetooth(getattr(self, "_bt_connected", None))

    def toggle_theme(self):
        """Apply the checkbox right away and remember it for next time."""
        self.dark = bool(self.dark_var.get())
        apply_theme(self.root, self.dark, self.style)
        self.apply_panel_themes()
        self.apply_widget_themes()
        self.settings["dark_mode"] = self.dark
        save_settings(self.settings)

    # ---- reading and saving keys -------------------------------------------
    def reload(self):
        reply = self.talk({"cmd": "get"})
        if not (reply and reply.get("ok")):
            return
        keys = reply["keys"]
        for out in OUTPUTS:
            for panel, combo in zip(self.panels, keys.get(out, [])):
                panel.pickers[out].set_combo(combo)
        self.bt_name_var.set(reply.get("bt_name", ""))
        self.show_bluetooth(reply.get("bt_connected"))
        self.status.set(f"Connected on {self.link.port_name}. "
                        "Press a pedal to see it light up.")

    def collect_keys(self):
        """Read every picker. Returns {output: [combo per pedal]} or None if invalid."""
        keys = {out: [] for out in OUTPUTS}
        for panel in self.panels:
            for out in OUTPUTS:
                combo, problem = panel.pickers[out].get_combo()
                if problem:
                    messagebox.showwarning(APP_TITLE, f"{panel.name} pedal "
                                           f"({OUTPUT_TITLES.get(out, out)}) {problem}.")
                    return None
                keys[out].append(combo)
        return keys

    def save(self):
        keys = self.collect_keys()
        if keys is None:
            return
        reply = self.talk({"cmd": "set", "keys": keys})
        if reply and reply.get("ok"):
            parts = []
            for i, panel in enumerate(self.panels):
                sends = [describe(keys[out][i]) for out in OUTPUTS]
                parts.append(f"{panel.name}: " + " | ".join(sends))
            self.status.set("Saved.  " + "   ".join(parts))
        elif reply:
            messagebox.showerror(APP_TITLE, f"The pedal said: {reply.get('error')}")

    # ---- Bluetooth (version 2 pedals) ---------------------------------------
    def show_bluetooth(self, connected):
        self._bt_connected = connected
        if connected is True:
            fill = "#2ecc71"
            text = "Connected"
        elif connected is False:
            fill = "#c0392b"
            text = "Not connected"
        else:
            fill = self.bt_idle_color
            text = "Unknown"
        self.bt_light.itemconfigure(self.bt_dot, fill=fill)
        self.bt_status.config(text=text)

    def check_bluetooth(self):
        """Every few seconds, ask the pedal whether the Bluetooth computer is connected."""
        if self.link:
            reply = self.talk({"cmd": "hello"}, quiet=True)
            if reply and reply.get("ok"):
                self.show_bluetooth(reply.get("bt_connected"))
        self.root.after(3000, self.check_bluetooth)

    def rename(self):
        name = self.bt_name_var.get().strip()
        if not 1 <= len(name) <= 29:
            messagebox.showwarning(APP_TITLE, "The name must be 1-29 characters.")
            return
        if not messagebox.askokcancel(APP_TITLE,
                f"Rename the pedal to \"{name}\"?\n\n"
                "The pedal will restart. Then, on the Bluetooth computer:\n"
                "  1. Remove the old pedal in Bluetooth settings\n"
                f"  2. Add device -> Bluetooth -> \"{name}\""):
            return
        reply = self.talk({"cmd": "set_name", "name": name})
        if reply and reply.get("ok"):
            self.wait_for_restart(f"Renamed to \"{name}\". Re-pair it on the Bluetooth computer.")
        elif reply:
            messagebox.showerror(APP_TITLE, f"The pedal said: {reply.get('error')}")

    def forget_pairings(self):
        if not messagebox.askokcancel(APP_TITLE,
                "Erase all Bluetooth pairings stored on the pedal?\n\n"
                "Use this if the Bluetooth computer shows the pedal as connected "
                "but no keys arrive.\n\nThe pedal will restart. Then, on the "
                "Bluetooth computer, remove the pedal and pair it again."):
            return
        reply = self.talk({"cmd": "forget_bt"})
        if reply and reply.get("ok"):
            self.wait_for_restart("Pairings erased. Remove and re-pair the pedal "
                                  "on the Bluetooth computer.")

    def wait_for_restart(self, done_message):
        """The pedal restarts after rename/forget: wait, then reconnect."""
        self.disconnect()
        self.done_message = done_message
        self.reconnect_tries = 0
        self.status.set("Pedal is restarting...")
        self.root.after(3000, self.try_reconnect)

    def try_reconnect(self):
        self.reconnect_tries += 1
        if self.connect():
            self.status.set(self.done_message)
        elif self.reconnect_tries < 10:
            self.status.set("Waiting for the pedal to come back...")
            self.root.after(1500, self.try_reconnect)
        else:
            self.status.set("The pedal didn't come back. Unplug it, plug it back in, "
                            "then click Connect.")

    # ---- talking safely -----------------------------------------------------
    def talk(self, message, quiet=False):
        """Send one command, handling a pedal that was unplugged."""
        if not self.link:
            return None
        try:
            return self.link.request(message)
        except (TimeoutError, serial.SerialException, OSError):
            self.disconnect()
            if not quiet:
                self.status.set("Lost the pedal. Plug it back in and click Connect.")
            else:
                self.status.set("Lost the pedal. Click Connect to try again.")
            return None

    # ---- live pedal lights --------------------------------------------------
    def poll(self):
        """Runs every 50 ms: check for press/release events from the pedal."""
        if self.link:
            try:
                events = self.link.events + [
                    m for m in self.link.read_lines() if "event" in m]
                self.link.events = []
                for event in events:
                    pedal = event.get("pedal", -1)
                    if 0 <= pedal < len(self.panels):
                        self.panels[pedal].set_lit(event["event"] == "press")
            except (serial.SerialException, OSError):
                self.disconnect()
                self.status.set("Lost the pedal. Plug it back in and click Connect.")
        self.root.after(50, self.poll)

    def quit(self):
        self.disconnect()
        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    App(window)
    window.mainloop()
