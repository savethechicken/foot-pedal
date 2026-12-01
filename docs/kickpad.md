# KickPad (fully printed): 3-pedal build with Pico 2 W

> **Draft** — copy to `docs/kickpad.md` on the `kickpad` branch. Items marked `TODO` still need your real details. Image links use `../images/kickpad/...`, which is the correct path once the file is in `docs/`; the photos are staged locally in `images/kickpad/`.

KickPad is a fully printed, three-pedal enclosure for the same electronics as the original foot pedal. Mine uses a **Raspberry Pi Pico 2 W**, but a Pico 2 W is only required if you want Bluetooth — that is, the **two-PC setup**, where one KickPad controls two computers at the same time. For a single PC, a Pico or Pico 2 works too. It runs the **same firmware and config apps** as the other builds — you choose the software path, not a different one.

The original three-pedal pedal is still available and being redesigned separately. KickPad is an alternative enclosure/build, not a replacement.

![KickPad, three printed pedals with the chicken logo on the middle pedal](../images/kickpad/kickpad-top.jpg)

*This is a test build: the springs weren't installed yet, which is why the pedals look uneven.*

**At a glance**

- Fully printed — including the pedal lids, which are a **friction fit**: no heat-set inserts and no screws to attach the pedals
- The **base** has a ribbed surface to reduce warping while printing — a bigger concern with PETG, but I saw it on early PLA prints too. The pedal lids are smooth
- Blue MX switches, chosen because you can hear them actuate — useful confirmation when you're not looking at your feet
- Uses the same compression springs as the original build: **6 or 8** of them. Two per pedal is standard; the middle pedal has four mounting points if you want extra resistance
- Works with **either** software build: single-PC (CircuitPython) or dual-PC (Arduino, USB + Bluetooth). **Both have been tested.**
- Parts are **not** interchangeable with the original three-pedal body — `TODO: confirm which parts, if any, do swap`

---

## Which software should I use?

| | Single PC | Dual PC |
|---|---|---|
| What it does | One USB keyboard on one computer | USB keyboard on one PC **and** Bluetooth keyboard on a second |
| Board | Pico / Pico 2 / **Pico 2 W** | **Pico 2 W only** |
| Firmware | CircuitPython (`firmware/`) | Arduino (`firmware-dual/FootPedalDual/`) |
| Config app | Pedal Config (`app/`) | Pedal Config Dual (`app-dual/`) |
| Full guide | [README](../README.md) | [Dual-PC Build](dual-pc-build.md) |
| Pins (my build) | GP28 / GP27 / GP26 | 28 / 27 / 26 |
| Tested on KickPad | ✅ Yes | ✅ Yes |

Both paths use the same KickPad body. The pins above are the ones I used — you can keep the original GP18/GP17/GP16 pins and direct wiring instead. **The config app does not care about pin numbers** — it talks to the Pico over USB serial, so the app instructions in either guide are unchanged.

> If you want Bluetooth, use the dual-PC build. CircuitPython cannot use the Pico 2 W'sBluetooth keyboard yet.

---

## KickPad design properties

| Field | Value |
|---|---|
| Project | KickPad |
| Part number | KP-3P-001 |
| Revision | A |
| Author | savethechicken |
| Organization | — |
| Description | Fully printed 3-pedal USB + Bluetooth macro foot controller (Pico 2 W), friction-fit pedals |
| Material | PLA or PETG (both printable). Mine is PLA — I'm waiting on other colors in PETG. The logo version uses 4 colors; the blank lid is single color |
| Finish | Textured / as-printed; the base has ribbing to prevent printing warp |
| License | [CC BY-NC-SA 4.0](../LICENSE-MODELS) (models, photos, docs); [MIT](../LICENSE-CODE) (firmware + app) |

Print and remix freely with credit. No selling files or prints. Remixes must use the same license. This matches the repo's existing license table.

---

## What's different from the original three-pedal build

| | Original three-pedal | KickPad |
|---|---|---|
| Body | Printed base + separate pedal plates | Fully printed base with a ribbed surface to reduce printing warp, plus smooth pedal lids. My personal version adds an inlaid logo on the middle pedal and embossed underside text |
| Pedal attachment | M3 heat-set inserts + M3 screws | **Friction fit** — the pedals push straight into place. No inserts, no screws |
| Return force | Metal compression springs, 2 per pedal (6 total) | Same springs, **6 or 8 total**: 2 per pedal, with 4 mounting points available on the middle pedal if you want a stiffer feel |
| Switch type | Cherry MX-style | Blue MX-style, chosen for the audible click on actuation |
| Switch connection | Direct wiring | 90-degree headers in my build (optional — direct wiring works too) |
| Ground wiring | Daisy-chained through Wago connectors to one Pico GND pin | Three separate Pico GND pins in my build; daisy-chaining to one GND works too |
| Pico location | Far-left pedal, USB port out the side | Center bay of the base, beside the middle switch |
| Pedal pins | GP18 / GP17 / GP16 | GP28 / GP27 / GP26 in my build (original pins also work) |
| Firmware edit needed | None | Only if you change pins — see [Firmware](#firmware) |
| Print files | `3d-print/three-pedal/`, `3d-print/pedals/` | `3d-print/kickpad/` |

These are choices I made for this build, not requirements. I used 90-degree headers for the switches, and the Pico mounting points in this base meant a different set of pins was convenient. A Pico is flexible about which pins it uses, so you can also direct-wire the switches to **GP18/17/16** and use the original configuration unchanged. GP28/27/26 are available on the Pico 2 W (unlike the wireless-reserved pins), so they work well here too.

---

## Wiring

![Inside the KickPad base: Pico in the center bay, three switches and the ground wiring](../images/kickpad/kickpad-internals-03.jpg)

Each pedal has one mechanical switch. In my build, one leg goes to its own Pico pin via a 90-degree header and the other leg goes to a ground pin. Direct wiring works just as well — the Pico isn't fussy about which pins you use. The Pico sits in the center bay beside the middle switch, which keeps the wiring runs short.

![Pico 2 W in the KickPad base, showing the 90-degree headers and three separate ground connections](../images/kickpad/kickpad-pico-headers.jpg)

Headers are optional. I used **90-degree headers** so the wires leave the board sideways and stay tidy in the base; you can solder wires directly instead.

**My build's pins** (if you keep the original GP18/GP17/GP16, use the [README wiring table](../README.md#wiring) instead — no firmware edit needed):

| Pedal | Arduino pin | GPIO | Pico 2 W physical pin |
|---|---|---|---|
| Left | `28` | GP28 (A2) | 34 |
| Middle | `27` | GP27 (A1) | 32 |
| Right | `26` | GP26 (A0) | 31 |
| All switches | — | GND | three separate GND pins |

⚠️ **Pin numbers are not physical pin numbers.** The Arduino firmware uses `28 / 27 / 26`, which are GPIO 28/27/26 (`A2 / A1 / A0`). On the Pico 2 W header those are **physical pins 34, 32 and 31** — *not* pins 28, 27 and 26. GP23, GP24, GP25 and GP29 are used internally by the wireless chip and are not available; the pins above are safe.

![Pico 2 W pinout, with GP26/GP27/GP28 at physical pins 31, 32 and 34](../images/kickpad/pico-2w-pinout.png)

*Pico 2 W pinout diagram adapted from [Raspberry Pi Ltd](https://www.raspberrypi.com/documentation/microcontrollers/pico-series.html), CC BY-SA 4.0.*

**Ground:** my build uses **three separate Pico GND pins — one per switch**. The original design daisy-chained all three grounds through Wago connectors to a single GND pin; that approach works here too. Use whichever is easier to wire.

**No diodes are needed:** each pedal has its own pin, so there is no keyboard-matrix ghosting.

---

## Parts

`TODO: fill in the BOM — this is the KickPad list, not the original list.`

| Item | Qty | Notes |
|---|---|---|
| Raspberry Pi Pico 2 W | 1 | Required for dual-PC; also works for single-PC (tested) |
| Blue MX-style switch | 3 | Chosen for the audible click when the pedal actuates |
| 3/8" × 3/4" (≈9.5 × 19.1 mm) compression spring | 6 or 8 | Same spring as the original design — see the [spring section](build-notes.md#spring). Two per pedal; the middle pedal has 4 mounting points if you want a stiffer return |
| Printed pedal lids | 3 | Friction fit — **no heat-set inserts and no screws** attach the pedals |
| M2 self-tapping screws | up to 4 | Mount the Pico in the center bay |
| 90-degree header pins | `TODO: qty` | Optional — I used these so the wires exit sideways; direct wiring is also fine |
| 22 AWG wire | — | any color |
| Skid / rubber feet | — | Not fitted yet — still locating the set bought for another project |

---

## Printing

| Setting | Value |
|---|---|
| Material | PLA or PETG (mine is PLA) |
| Supports | **None** |
| Layer height | 0.25 mm per object (project default is 0.20 mm) |
| Wall loops | 2 |
| Infill | 15% |
| Nozzle | 0.4 mm |
| Bed | Textured PEI |
| Printer used | Snapmaker U1 |
| Slicer | OrcaSlicer 2.5.0 / Bambu Studio 02.08.01.55 |

The base footprint is about **270 × 233 mm**, so it needs a bed at least that large to print in one piece. `TODO: split version for smaller beds?`

> The ribbing on the **base** is intentional. It breaks up the large flat surface, which would otherwise be prone to warping while printing — a bigger concern with PETG, but I saw it on early PLA prints too. The pedal lids stay smooth.

| Plate | Contents |
|---|---|
| 1 | Base |
| 2 | Left and right pedal lids |
| 3 | Middle pedal, plus a wipe tower for the multi-color logo |

| File | Qty | Notes |
|---|---|---|
| `../3d-print/kickpad/TODO-blank-lid.3mf` | 1 | Public release: blank lid with **KickPad** on the underside. `TODO: confirm filename` |

### Customizing the lid

The photos on this page show my personal version, with the chicken logo on the middle pedal and **SAVETHECHICKEN** embossed on the underside. That exact project file is private (or kept on its own branch) and is not part of the public release. The published `.3mf` uses a blank lid with **KickPad** in place of the name.

Both the lettering and the logo are just geometry and filament colors in the slicer, so they're easy to change if you want your own version.

For general print settings that also apply here, see [Print Settings in build notes](build-notes.md#print-settings).

---

## Assembly

The pedal lids are a **friction fit**. Unlike the original three-pedal build, there are no heat-set inserts and no screws holding the *pedals* on — the Pico itself is still mounted with M2 screws.

1. **Wire the switches and mount the Pico** as shown in [Wiring](#wiring). The Pico sits in the center bay beside the middle switch, screwed in with M2 self-tapping screws.
2. **Insert the springs** — two per pedal (6 total). The middle pedal has four mounting points if you want to add a second pair there (8 total) for a stiffer return.
3. **Put each pedal straight down onto its springs**, so the springs seat in the designed holes in the lid.
4. **Push the back of the lid onto the hinge.**
5. **Push the pedal slightly toward the top of the base.** This lets the pedal seat into the base. The opening is offset, so pressing the pedal doesn't pop it back out.
6. Repeat for the other two pedals.

### Removing a pedal

1. **Fully depress the pedal** and hold it down against the base.
2. While holding it there, **lift up on the base of the pedal lid** with a fingernail or a plastic pry tool until it comes free.

A plastic pry tool is safer than metal if you want to avoid marking the print. There is nothing to unscrew.

The blue switches give an audible click when the pedal actuates, so you get confirmation of each press without looking down.

![KickPad internals, early wiring](../images/kickpad/kickpad-internals-01.jpg)

![KickPad internals, Pico and switches mounted](../images/kickpad/kickpad-internals-02.jpg)

![KickPad internals, finished wiring](../images/kickpad/kickpad-internals-03.jpg)

![KickPad base underside, ribbed surface](../images/kickpad/kickpad-underside-01.jpg)

![KickPad base underside, embossed SAVETHECHICKEN lettering](../images/kickpad/kickpad-underside-02.jpg)

![KickPad base underside, angled view](../images/kickpad/kickpad-underside-03.jpg)

In the personal version shown here, the base underside has the ribbed texture and embossed **SAVETHECHICKEN** lettering, while the middle pedal lid carries the chicken logo in contrasting filament. The public file uses a blank lid instead — see [Customizing the lid](#customizing-the-lid).

---

## Firmware

### Before you upload: pedal pins

The firmware in this repo uses the original GP18/GP17/GP16 pins. **If you keep those pins and direct-wire the switches, no edit is needed** — skip to the guides below.

If you follow my header layout, change the `PEDAL_PINS` line to `28, 27, 26` (left to right) **before** building or copying the firmware.

**Dual-PC (Arduino), `firmware-dual/FootPedalDual/FootPedalDual.ino`:**

```cpp
const int PEDAL_PINS[PEDAL_COUNT]  = {28, 27, 26};  // my KickPad build, left to right
```

**Single-PC (CircuitPython), `firmware/code.py` and `firmware/boot.py`:**

```python
# code.py - BUILD SETTINGS, left to right
PEDAL_PINS = (board.GP28, board.GP27, board.GP26)

# boot.py - hold the left pedal at plug-in to show the CIRCUITPY drive
SHOW_DRIVE_PIN = board.GP28
```

> `TODO: consider adding a KickPad variant to the repo so builders don't have to edit the sketch by hand — e.g. a commented pin block at the top of the .ino, or a second sketch. Decide before publishing.`

Then follow **one** of these guides — do not mix them:

- **Dual PC:** [Dual-PC Build guide](dual-pc-build.md) — Arduino IDE, board `Raspberry Pi Pico 2W`, **IP/Bluetooth Stack: IPv4 + Bluetooth**, USB Stack: Pico SDK, ArduinoJson v7. Pair the Bluetooth PC as described there, and **re-pair after every firmware upload**.
- **Single PC:** [README firmware section](../README.md#firmware) — flash the [Pico 2 W CircuitPython UF2](https://circuitpython.org/board/raspberry_pi_pico2_w/), then copy `boot.py`, `code.py` and `lib/` to the `CIRCUITPY` drive. Hold the **left** pedal while plugging in to show the drive.

### Default keys

| | Left | Middle | Right |
|---|---|---|---|
| Single-PC (USB) | F13 | F14 | F15 |
| Dual-PC, USB PC | F13 | F14 | F14 |
| Dual-PC, Bluetooth PC | (none) | Numpad `/` | Numpad `*` |

Change them with the matching config app:

- **Pedal Config** (single-PC): `py app/pedal_config.py`
- **Pedal Config Dual** (dual-PC): `py app-dual/pedal_config_dual.py`

`TODO: link to the Release .exe builds if you want that called out here too.`

---

## Testing notes

- **Dual-PC (Arduino):** tested on the Pico 2 W with `PEDAL_PINS = {28, 27, 26}` — this is the build used for the KickPad.
- **Single-PC (CircuitPython):** also tested on the Pico 2 W with `PEDAL_PINS = (board.GP28, board.GP27, board.GP26)`.
- Blue MX switches tested and kept for audible actuation feedback.
- `TODO: add dates, travel/feel notes, and any changes from Rev A`

---

## Troubleshooting

| Problem | Fix |
|---|---|
| No pedal responds after upload | If you followed my header layout, the firmware still has the original pins — set `PEDAL_PINS` to `{28, 27, 26}` (Arduino) or `PEDAL_PINS = (board.GP28, board.GP27, board.GP26)` (CircuitPython). If you kept the original pins, check the wiring instead |
| App says "Use Pedal Config instead" | You flashed CircuitPython — use **Pedal Config**, not Pedal Config Dual |
| App says "No pedal found" | Close Arduino Serial Monitor / Thonny; only one program can use the serial port |
| Bluetooth PC shows "Connected" but no keys arrive | Re-pair after every firmware upload (see the [dual-PC guide](dual-pc-build.md)) |
| Game won't accept the key | Use Numpad `/` `*` `-` `+` `Enter`, not F13–F24 |
| Pedal pops out or feels loose | Reseat it: push the back of the lid onto the hinge, then push the pedal slightly toward the top of the base so it sits in the offset opening |
| Pedal won't come off | Hold it fully depressed, then lift the base of the lid with a fingernail or plastic pry tool ([see Removing a pedal](#removing-a-pedal)) |

For the full troubleshooting tables, see the [README](../README.md) and [dual-PC build guide](dual-pc-build.md).

---

## Where to go next

- [Project README](../README.md) — overview, single-PC build, materials, original three-pedal design
- [Dual-PC Build](dual-pc-build.md) — USB + Bluetooth setup, key choice, Discord example, software KVM notes
- [Build notes](build-notes.md) — original design log, spring testing, print settings, code history

Designed by [savethechicken](https://github.com/savethechicken).
