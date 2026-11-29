import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv="NA"):
    try: return getattr(o,n)
    except Exception: return dv

d = odrive.find_any(timeout=15); ax = d.axis0
ax.requested_state = AXIS_STATE_IDLE
time.sleep(0.2)

ax.config.startup_closed_loop_control = False
ax.config.startup_encoder_offset_calibration = False
ax.motor.config.current_lim = 0.5
ax.motor.config.current_lim_margin = 0.5
ax.motor.config.calibration_current = 0.4
ax.motor.config.resistance_calib_max_voltage = 1.0
ax.motor.config.requested_current_range = 20.0
ax.controller.config.pos_gain = 20.0
ax.controller.config.vel_gain = 0.010
ax.controller.config.vel_integrator_gain = 0.10
ax.controller.config.vel_limit = 20.0
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH

ax.error = 0
ax.motor.error = 0
ax.encoder.error = 0
ax.controller.error = 0
print("set: startup_cl=%s startup_enc=%s Ilim=%.2f calibI=%.2f pos=%.1f vel=%.4f" % (
    ax.config.startup_closed_loop_control, ax.config.startup_encoder_offset_calibration,
    ax.motor.config.current_lim, ax.motor.config.calibration_current,
    ax.controller.config.pos_gain, ax.controller.config.vel_gain))
try:
    d.save_configuration()
    print("saved")
except Exception as e:
    print("save ->", type(e).__name__, "(reboot)")
time.sleep(7)
try:
    d2 = odrive.find_any(timeout=15); a2 = d2.axis0
    print("AFTER BOOT: state=%d startup_cl=%s Ilim=%.2f pos=%.1f vel=%.4f Kt=%.6f" % (
        a2.current_state, a2.config.startup_closed_loop_control,
        a2.motor.config.current_lim, a2.controller.config.pos_gain,
        a2.controller.config.vel_gain, a2.motor.config.torque_constant))
    print("err: axis=%d motor=%d enc=%d" % (a2.error, a2.motor.error, a2.encoder.error))
except Exception as e:
    print("reconnect:", type(e).__name__)
