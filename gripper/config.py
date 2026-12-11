"""
Configuration for the gripper stepper controller (Path B: Raspberry Pi + MicrostepDriver).

The gripper is a scissor/parallel-jaw gripper driven by a small bipolar stepper
through a STEP/DIR MicrostepDriver, exactly like the magazine motor.

A gripper is tuned by FEEL, not by exact mm:
  - OPEN_TRAVEL_MM / CLOSE_TRAVEL_MM = how far the jaws move for O / C.
  - Increase CLOSE_TRAVEL_MM until it grips the object firmly (but see the note
    on holding torque / current below).
Measure/adjust these on the bench. Start conservative so nothing jams.
"""

# ---------------------------------------------------------------------------
# GPIO pin assignments (BCM numbering) -> MicrostepDriver signal side
# ---------------------------------------------------------------------------
PUL_PIN = 18   # -> driver PUL+   (physical pin 12)
DIR_PIN = 23   # -> driver DIR+   (physical pin 16)
ENA_PIN = 24   # -> driver ENA+   (physical pin 18)
# PUL- / DIR- / ENA- -> all to Pi GND (common-cathode, active-high).

# ---------------------------------------------------------------------------
# Signal polarity
# ---------------------------------------------------------------------------
ACTIVE_HIGH = True       # flip to False for common-anode wiring (+ to 3.3V)
ENABLE_INVERTED = False

# Keep the driver energised after a move so the jaws HOLD their grip.
# A gripper must keep clamping force, so we do NOT disable between moves.
HOLD_AFTER_MOVE = True

# ---------------------------------------------------------------------------
# Motion parameters
# ---------------------------------------------------------------------------
STEPS_PER_REV = 200      # 1.8 deg motor = 200 full steps/rev
MICROSTEPS = 8           # driver DIP S1..S3 = 1600 pulse/rev (8 microsteps)
PULSES_PER_REV = STEPS_PER_REV * MICROSTEPS  # = 1600

# How far the lead screw moves the jaws per motor revolution. MEASURE like the
# magazine (one rev -> measure jaw travel). Used only to express travel in mm.
LEAD_MM = 2.0
PULSES_PER_MM = PULSES_PER_REV / LEAD_MM

# Which DIR level opens the jaws. If O closes and C opens, flip this.
OPEN_IS_HIGH = False     # flipped: O now opens and C closes (was reversed)

# How far the jaws travel for a full open / close command (mm).
# Tune these: OPEN wide enough to clear the object, CLOSE enough to grip it.
OPEN_TRAVEL_MM = 9.0
CLOSE_TRAVEL_MM = 9.0

# ---------------------------------------------------------------------------
# Speed (with acceleration ramp)
# ---------------------------------------------------------------------------
# Grippers want moderate, steady speed and firm torque, not max rpm.
MIN_DELAY = 0.00008      # fastest we have tried. NOTE: this jammed before. If it
                         # jams/buzzes again, the motor is past its limit at the
                         # current torque -> either raise the driver DIP current
                         # (S4-S6) for more torque, or set this back to 0.00015.
START_DELAY = 0.0008     # slow, safe start (raise if it stalls at the start)
ACCEL_STEPS = 400        # longer ramp so it can reach the faster cruise without
                         # stalling

STEP_DELAY = MIN_DELAY   # fallback for any non-ramped move
