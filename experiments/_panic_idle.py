import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
try:
    d = odrive.find_any(timeout=8)
except Exception as e:
    print("NO_DEVICE:", type(e).__name__); sys.exit(1)
ax = d.axis0
print("state before =", ax.current_state, "err =", ax.error, "motor_err =", ax.motor.error)
ax.requested_state = AXIS_STATE_IDLE
time.sleep(0.3)
print("state after IDLE =", ax.current_state)
print("startup_closed_loop_control =", getattr(ax.config, "startup_closed_loop_control", "N/A"))
print("startup_motor_calibration =", getattr(ax.config, "startup_motor_calibration", "N/A"))
print("enable_watchdog =", getattr(ax.config, "enable_watchdog", "N/A"))
print("gains: pos=%.1f vel=%.4f veli=%.3f Kt=%.6f" % (
    ax.controller.config.pos_gain, ax.controller.config.vel_gain,
    ax.controller.config.vel_integrator_gain, ax.motor.config.torque_constant))
