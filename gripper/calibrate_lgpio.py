#!/usr/bin/env python3
"""
Gripper calibration + wiring test. Run this FIRST.

  1) Enable + hold      - energise; jaws should resist being moved by hand.
  2) One revolution OPEN - sends PULSES_PER_REV pulses opening. Measure jaw
                           travel -> that mm value is LEAD_MM in config.py.
  3) One revolution CLOSE
  4) Open OPEN_TRAVEL_MM  - test the configured open amount.
  5) Close CLOSE_TRAVEL_MM- test the configured close/grip amount.
  6) Disable             - release the jaws (free to move by hand).
  q) Quit

If O/C are reversed (option 2 closes instead of opens), flip OPEN_IS_HIGH
in config.py.
"""

import config
from stepper_lgpio import Stepper


def main():
    s = Stepper()
    print(__doc__)
    print(f"PULSES_PER_REV={config.PULSES_PER_REV}  LEAD_MM={config.LEAD_MM}  "
          f"OPEN={config.OPEN_TRAVEL_MM}mm  CLOSE={config.CLOSE_TRAVEL_MM}mm")
    try:
        while True:
            c = input("choice> ").strip().lower()
            if c == "1":
                s.enable(); print("holding")
            elif c == "2":
                print("one rev OPEN..."); s.move_one_rev(opening=True)
                print("measure jaw travel -> LEAD_MM")
            elif c == "3":
                print("one rev CLOSE..."); s.move_one_rev(opening=False)
            elif c == "4":
                print(f"open {s.move_mm(config.OPEN_TRAVEL_MM, opening=True):.2f} mm")
            elif c == "5":
                print(f"close {abs(s.move_mm(config.CLOSE_TRAVEL_MM, opening=False)):.2f} mm")
            elif c == "6":
                s.disable(); print("released")
            elif c == "q":
                break
            else:
                print("pick 1-6 or q")
    finally:
        s.cleanup()


if __name__ == "__main__":
    main()
