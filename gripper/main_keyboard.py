#!/usr/bin/env python3
"""
Gripper controller driven by the KEYBOARD (Path B: Pi + MicrostepDriver).
Uses lgpio (works on Ubuntu and Raspberry Pi OS).

KEYS (terminal must be focused):
  O : OPEN the jaws   (move OPEN_TRAVEL_MM in the opening direction)
  C : CLOSE the jaws  (move CLOSE_TRAVEL_MM to grip) and HOLD
  s : stop any motion immediately
  q : quit

The driver stays energised after closing so the jaws keep their grip
(config.HOLD_AFTER_MOVE). Press O to release.

Requires: sudo apt install -y python3-lgpio
Run:      python3 main_keyboard.py    (or: sudo python3 main_keyboard.py)
"""

import sys
import termios
import tty
import threading

import config
from stepper_lgpio import Stepper


class State:
    UNKNOWN = "UNKNOWN"
    OPEN = "OPEN"
    CLOSED = "CLOSED"


class Gripper:
    def __init__(self):
        self.stepper = Stepper()
        self._moving = threading.Event()
        self.state = State.UNKNOWN

    def open(self):
        if self._moving.is_set():
            print("[O] ignored - still moving")
            return
        self._moving.set()

        def run():
            try:
                self.stepper.move_mm(config.OPEN_TRAVEL_MM, opening=True)
                self.state = State.OPEN
                print(f"[O] opened ({config.OPEN_TRAVEL_MM:.1f} mm)")
            finally:
                self._moving.clear()

        threading.Thread(target=run, daemon=True).start()

    def close(self):
        if self._moving.is_set():
            print("[C] ignored - still moving")
            return
        self._moving.set()

        def run():
            try:
                self.stepper.move_mm(config.CLOSE_TRAVEL_MM, opening=False)
                self.state = State.CLOSED
                print(f"[C] closed/gripping ({config.CLOSE_TRAVEL_MM:.1f} mm) - holding")
            finally:
                self._moving.clear()

        threading.Thread(target=run, daemon=True).start()

    def stop(self):
        print("[s] stop")
        self.stepper.cancel()


def read_key():
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd)
        ch = sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
    return ch


def main():
    g = Gripper()
    print("Gripper ready.  O = open   C = close/grip   s = stop   q = quit")
    try:
        while True:
            key = read_key()
            if key in ("o", "O"):
                g.open()
            elif key in ("c", "C"):
                g.close()
            elif key in ("s", "S"):
                g.stop()
            elif key in ("q", "Q") or key == "\x03":
                print("\nExiting.")
                break
    finally:
        g.stepper.cleanup()


if __name__ == "__main__":
    main()
