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
ax.motor.config.torque_constant = 0.008438
ax.motor.config.current_lim = 2.0
ax.motor.config.current_lim_margin = 2.0
ax.motor.config.pre_calibrated = True
ax.encoder.config.pre_calibrated = True
ax.controller.config.pos_gain = 20.0
ax.controller.config.vel_gain = 0.010
ax.controller.config.vel_integrator_gain = 0.10
ax.controller.config.vel_limit = 20.0
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
ax.config.startup_closed_loop_control = False
ax.config.startup_encoder_offset_calibration = False
ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0
print("saving: R=%.4f L=%.2fuH is_ready=%s Ilim=%.1f" % (
    ax.motor.config.phase_resistance, ax.motor.config.phase_inductance*1e6,
    ax.encoder.is_ready, ax.motor.config.current_lim))
try:
    d.save_configuration(); print("saved")
except Exception as e:
    print("save ->", type(e).__name__)
time.sleep(7)
d2 = odrive.find_any(timeout=15); a2 = d2.axis0
print("AFTER BOOT: state=%d is_ready=%s startup_cl=%s Ilim=%.1f pos=%.1f vel=%.4f veli=%.2f R=%.4f L=%.2fuH err=%d/%d" % (
    a2.current_state, a2.encoder.is_ready, a2.config.startup_closed_loop_control,
    a2.motor.config.current_lim, a2.controller.config.pos_gain, a2.controller.config.vel_gain,
    a2.controller.config.vel_integrator_gain, a2.motor.config.phase_resistance,
    a2.motor.config.phase_inductance*1e6, a2.error, a2.motor.error))
