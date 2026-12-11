"""
Low-level stepper driver wrapper using lgpio (Ubuntu and Raspberry Pi OS).

STEP/DIR pulses to a MicrostepDriver, with a trapezoidal speed ramp and a
cancellable move so STOP interrupts immediately. For the gripper the driver is
kept energised after a move (HOLD_AFTER_MOVE) so the jaws keep their grip.

Requires: sudo apt install -y python3-lgpio
"""

import time
import threading

import lgpio

import config


class Stepper:
    def __init__(self):
        self._lock = threading.Lock()
        self._cancel = threading.Event()
        self.position_mm = 0.0  # jaw position relative to start (open +)

        self._h = lgpio.gpiochip_open(0)   # Pi 4 = 0 (Pi 5 = 4)
        for pin in (config.PUL_PIN, config.DIR_PIN, config.ENA_PIN):
            lgpio.gpio_claim_output(self._h, pin, 0)

        self._write(config.PUL_PIN, False)
        self.set_direction(opening=True)
        self.disable()

    def _write(self, pin, logical_high):
        level = logical_high if config.ACTIVE_HIGH else (not logical_high)
        lgpio.gpio_write(self._h, pin, 1 if level else 0)

    def enable(self):
        self._write(config.ENA_PIN, not config.ENABLE_INVERTED)
        time.sleep(0.01)

    def disable(self):
        self._write(config.ENA_PIN, config.ENABLE_INVERTED)

    def set_direction(self, opening):
        want = opening if config.OPEN_IS_HIGH else (not opening)
        self._write(config.DIR_PIN, want)
        time.sleep(0.00001)

    def cancel(self):
        self._cancel.set()

    def _delay_for(self, i, pulses, accel, start_d, min_d):
        if accel <= 0 or start_d <= min_d:
            return min_d
        from_end = min(i, pulses - 1 - i)
        if from_end >= accel:
            return min_d
        return start_d + (min_d - start_d) * (from_end / accel)

    def move_pulses(self, pulses, opening):
        with self._lock:
            self._cancel.clear()
            self.set_direction(opening)
            self.enable()
            sent = 0
            pul_on = 1 if config.ACTIVE_HIGH else 0
            pul_off = 0 if config.ACTIVE_HIGH else 1
            min_d = getattr(config, "MIN_DELAY", config.STEP_DELAY)
            start_d = getattr(config, "START_DELAY", min_d)
            accel = getattr(config, "ACCEL_STEPS", 0)
            for i in range(pulses):
                if self._cancel.is_set():
                    break
                d = self._delay_for(i, pulses, accel, start_d, min_d)
                lgpio.gpio_write(self._h, config.PUL_PIN, pul_on)
                time.sleep(d)
                lgpio.gpio_write(self._h, config.PUL_PIN, pul_off)
                time.sleep(d)
                sent += 1
            # keep holding (grip) unless configured otherwise
            if not getattr(config, "HOLD_AFTER_MOVE", True):
                self.disable()
            return sent

    def move_mm(self, mm, opening=True):
        pulses = int(round(mm * config.PULSES_PER_MM))
        sent = self.move_pulses(pulses, opening)
        moved = (sent / config.PULSES_PER_MM) * (1 if opening else -1)
        self.position_mm += moved
        return moved

    def move_one_rev(self, opening=True):
        return self.move_pulses(config.PULSES_PER_REV, opening)

    def cleanup(self):
        self.disable()
        lgpio.gpiochip_close(self._h)
