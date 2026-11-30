# Dual-PC Build (Pico 2 W): USB + Bluetooth

One pedal, two computers. The pedal plugs into one PC by USB and connects to a second PC by Bluetooth. Each pedal can send a key (or combo) to either PC, or to both at once.

**Example (my setup):**

| Pedal | USB computer (stream PC) | Bluetooth computer (gaming PC) |
|---|---|---|
| Left | F13: Discord Mute | nothing |
| Middle | F14: Discord Push to Mute | Numpad /: game push-to-talk 1 |
| Right | F14: Discord Push to Mute | Numpad *: game push-to-talk 2 |

Holding the middle pedal mutes Discord on one PC **and** opens the game mic on the other. Letting go reverses both.

> This is an **upgrade** to the standard pedal, not a replacement. For a single computer, the CircuitPython build in the main [README](../README.md) is simpler.

---

## What's different from the standard build

| | Standard build | Dual-PC build |
|---|---|---|
| Board | Pico or Pico 2 | **Pico 2 W** (must be the W) |
| Firmware | CircuitPython (`firmware/`) | Arduino (`firmware-dual/FootPedalDual/`) |
| App | Pedal Config (`app/`) | **Pedal Config Dual** (`app-dual/`) |
| Wiring | GP18 / GP17 / GP16 + GND | **Same**; the Pico 2 W is a drop-in replacement |

Each app recognizes the other pedal type and tells you to use the right app.

> **Why Arduino?** CircuitPython can't use the Pico 2 W's Bluetooth yet, and MicroPython can't do the secure pairing Windows requires for a keyboard. The Arduino-Pico core supports both, and runs the USB and Bluetooth keyboards at the same time.

---

## 1. Install the Arduino IDE and Pico support (one time)

1. Install **Arduino IDE 2.x** from https://www.arduino.cc/en/software.
2. **File → Preferences → Additional boards manager URLs**, paste:
   ```
   https://github.com/earlephilhower/arduino-pico/releases/download/global/package_rp2040_index.json
   ```
3. **Tools → Board → Boards Manager**, search `pico`, install **"Raspberry Pi Pico/RP2040/RP2350" by Earle F. Philhower, III** (not the "Arduino Mbed OS" one).
4. **Tools → Manage Libraries**, search `ArduinoJson`, install **ArduinoJson by Benoit Blanchon** (version 7). *Not* "Arduino_JSON". Without it you'll get `ArduinoJson.h: No such file or directory`.

## 2. Open the firmware

The Arduino IDE requires a sketch to live in a folder with the same name:
```
Documents\Arduino\FootPedalDual\FootPedalDual.ino
```
Copy `firmware-dual/FootPedalDual/` there, then **File → Open** the `.ino`.

> If the IDE says *"A folder named FootPedalDual already exists,"* you have an older copy. Replace the `.ino` inside that folder instead of opening the new one from Downloads.

## 3. Tools menu settings (important)

| Setting | Choose |
|---|---|
| Board | Raspberry Pi Pico/RP2040/RP2350 → **Raspberry Pi Pico 2W** |
| **IP/Bluetooth Stack** | **IPv4 + Bluetooth** (without this, Bluetooth isn't built in) |
| USB Stack | Pico SDK (default) |

## 4. Upload

- **First upload on a new board:** unplug the Pico, **hold BOOTSEL**, plug it in, release. In **Tools → Port** pick the **UF2 Board** entry. Click **Upload**.
- **After that:** pick the Pico's normal COM port and click Upload. No BOOTSEL needed.

> Build with the Arduino IDE itself. `.uf2` files built with other tool setups produced "USB device not recognized" during testing.

On first start the pedal loads the default keys in the table above and saves them to its flash memory.

## 5. Pair with the Bluetooth computer

On the Bluetooth PC: **Settings → Bluetooth & devices → Add device → Bluetooth → "Foot Pedal."**

> ⚠️ **Re-pair after every firmware upload.** An upload can wipe the pedal's saved pairing while Windows keeps its old copy. Windows will still show **"Connected"** but no keys arrive. Fix: **remove "Foot Pedal"** in Windows, unplug and replug the pedal, and pair again. (The app's **Forget Pairings** button does the pedal side.)

Reconnecting after a PC restart or sleep is automatic.

## 6. Set your keys with Pedal Config Dual

```
py -m pip install pyserial
py app-dual/pedal_config_dual.py
```

Or build an `.exe` (no Python needed to run it afterward):
```
py -m pip install pyinstaller
py -m PyInstaller --onefile --windowed --name "Pedal Config Dual" app-dual/pedal_config_dual.py
```

For each pedal there are two pickers, **USB computer** and **Bluetooth computer**, each with Ctrl/Shift/Alt/Win and a key, or **(none)**. Click **Save to Pedal**; keys apply immediately and survive unplugging.

The **Bluetooth** section shows connection status, lets you **Rename** the pedal (needed if you run two dual pedals; requires re-pairing) and **Forget Pairings**.

> Close the Arduino Serial Monitor (and Thonny) first. Only one program can use the pedal's port at a time.

---

## Choosing keys (lessons learned)

**USB computer (Discord, Stream Deck, OBS, AutoHotkey):** **F13–F24** are ideal. They don't exist on real keyboards, so nothing else uses them.

**Bluetooth computer (games):**
- ❌ **Many games ignore F13–F24.** The key arrives, but the game's keybind screen just won't register it.
- ✅ **Use Numpad / \* − + or Enter.** Games accept them, they're rarely bound, and they ignore Num Lock.
- ⚠️ **Avoid Numpad 0–9 and Numpad .** They depend on Num Lock: with it off, Numpad 1 arrives as **End**, Numpad 8 as **Up arrow**, and so on. PCs without a numpad usually have Num Lock off with no way to turn it on. The app lists these last, marked "(needs Num Lock)."

**Shared keys are fine.** Two pedals can send the same key (Middle and Right both send F14 above). The key stays held until the *last* pedal using it is released.

**Testing keys:** F13–F24 and numpad keys don't type anything visible. Use https://www.toptal.com/developers/keycode to see what actually arrives.

---

## Discord setup example

Discord (desktop app) on the USB computer, **Settings → Keybinds**:
- **Toggle Mute** → F13 (left pedal)
- **Push to Mute** → F14 (middle or right pedal). *Push to Mute* keeps you muted only while held, so it follows the pedal. Toggle Mute would stay muted after release.

---

## If you share a keyboard between the PCs (Input Director, Synergy, etc.)

Software KVMs forward the master PC's input, including the pedal's Bluetooth keys, to the other PC **while your cursor is on that PC's screen**.

- **During normal use** (cursor on the Bluetooth PC), each PC only gets its own keys.
- **When recording a keybind on the USB PC,** the forwarded key gets recorded too (Discord saved "F15 + F17" instead of "F15"). **Turn off Bluetooth on the other PC** while you set the bind, then turn it back on.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ArduinoJson.h: No such file or directory` | Install **ArduinoJson by Benoit Blanchon** (step 1) |
| "Folder named FootPedalDual already exists" | Replace the `.ino` inside your existing `FootPedalDual` folder |
| "USB device not recognized," no LED | Rebuild and upload from the Arduino IDE with the Tools settings above |
| Bluetooth PC shows "Connected" but no keys arrive | Remove the pedal in Windows Bluetooth, replug the pedal, pair again |
| Game won't accept the pedal key | Use Numpad / \* − + Enter instead of F13–F24 |
| Numpad 1 acts like End | Num Lock is off; use Numpad / \* − + Enter |
| App says "No pedal found" | Close Serial Monitor / Thonny; replug the pedal |
| App says "Use Pedal Config instead" | That's a CircuitPython pedal; use the standard app |

## Checking the pedal without the app

Arduino IDE **Tools → Serial Monitor**, line ending **Newline**, **115200** baud. Send:
```
{"cmd":"get"}
```
The reply shows the firmware version, keys, Bluetooth name and `"bt_connected"`. Pressing a pedal prints `{"event":"press","pedal":0}`.
