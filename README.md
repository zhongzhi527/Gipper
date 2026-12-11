# Gipper — Stepper Gripper Controller

Controls a scissor/parallel-jaw gripper driven by a small bipolar stepper
through a STEP/DIR **MicrostepDriver** and a **Raspberry Pi 4B** (Path B — the
same control style as the magazine, moved off the Arduino L293D motor shield).

Keyboard control (`gripper/main_keyboard.py`):
- **O** — open the jaws
- **C** — close the jaws (grip) and hold
- **s** — stop immediately
- **q** — quit

---

## 1. Hardware

### Driver DIP switches (match the table printed on the driver)
| Switch | Set to | Why |
|--------|--------|-----|
| S1 | OFF | microstep = 8 (1600 pulse/rev) |
| S2 | ON  | " |
| S3 | OFF | " |
| S4..S6 | current | set to the gripper motor's rated current (start low, raise if the grip is too weak — see below). |

### Motor → driver
4-wire bipolar stepper: the two coil pairs go to A+/A- and B+/B-. If you don't
know the colours, find the pairs with a multimeter (two wires that read a few
ohms are one coil). Do this with power OFF.

### Power → driver
- `VCC` → bench PSU **+** (the gripper motor is rated 12-24 V; 24 V is fine)
- `GND` → bench PSU **−**
- ⚠️ Motor voltage must never touch the Pi. They share only GND.

### Pi → driver signals (common-cathode / active-high)
| Driver | Pi (BCM) | Pi physical pin |
|--------|----------|-----------------|
| PUL+ | GPIO18 | 12 |
| DIR+ | GPIO23 | 16 |
| ENA+ | GPIO24 | 18 |
| PUL- / DIR- / ENA- | all → GND | 14 |

If the motor won't move, switch to common-anode (+ to 3.3 V, GPIOs on the -
pins) and set `ACTIVE_HIGH = False`.

---

## 2. Software setup (Pi)
```bash
sudo apt update
sudo apt install -y python3-lgpio
cd gripper
```

## 3. Bring-up
```bash
python3 calibrate_lgpio.py
```
- `1` — jaws should resist being moved by hand (holding).
- `2` — one revolution OPEN; measure jaw travel → set `LEAD_MM` in `config.py`.
  If it CLOSES instead, flip `OPEN_IS_HIGH`.
- `4` / `5` — test the configured open / close amounts. Adjust
  `OPEN_TRAVEL_MM` / `CLOSE_TRAVEL_MM` so it clears and grips your object.

## 4. Run
```bash
python3 main_keyboard.py
```
`O` opens, `C` closes & holds, `s` stops, `q` quits.

---

## About the "power problem" (why it moved off the Arduino shield)

The old setup used an Arduino + **L293D motor shield**. The L293D is an old
bipolar driver that **drops ~2 V and can only push ~0.6 A per channel**, so a
gripper motor often gets too little current to produce a firm grip, overheats,
or stalls — which looks like "a power problem". The MicrostepDriver here is a
modern current-chopping driver: it regulates the set current regardless of
supply, so the grip is stronger and more repeatable.

**If the grip is too weak** (jaws touch but don't clamp): raise the current via
the driver DIP switches S4-S6 (stay at/below the motor's rated current), and/or
increase `CLOSE_TRAVEL_MM` so it drives further into the object. The driver
keeps holding current after closing (`HOLD_AFTER_MOVE = True`) so the grip is
maintained.

**If the motor gets hot while idle:** that holding current is normal for a
stepper. If too hot, lower the DIP current a notch.
