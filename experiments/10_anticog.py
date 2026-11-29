import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv=0.0):
    try: return getattr(o,n)
    except Exception: return dv

d = odrive.find_any(timeout=15); ax = d.axis0
ac = ax.controller.config.anticogging
ac.calib_pos_threshold = 5.0
ac.calib_vel_threshold = 20.0
ax.motor.config.current_lim = 4.0
ax.motor.config.current_lim_margin = 6.0
ax.controller.config.pos_gain = 20.0
ax.controller.config.vel_gain = 0.010
ax.controller.config.vel_integrator_gain = 0.10
ax.controller.config.vel_limit = 20.0
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0
ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
time.sleep(0.5)
print("state=%d ready=%s" % (ax.current_state, ax.encoder.is_ready))
ax.controller.start_anticogging_calibration()
time.sleep(0.5)
print("calib started, calib_flag=%s" % ac.calib_anticogging)
t0=time.time(); last=-1
while time.time()-t0 < 420:
    idx = ac.index
    if idx % 200 < last or idx != last:
        if idx % 200 == 0 or idx < last:
            print("  %4d/3600  t=%.0fs  iq=%.2f" % (idx, time.time()-t0, ax.motor.current_control.Iq_measured))
        last = idx
    if not ac.calib_anticogging and time.time()-t0 > 2:
        break
    time.sleep(0.5)
print("done: calib_flag=%s index=%d elapsed=%.0fs valid=%s pre_cal=%s" % (
    ac.calib_anticogging, ac.index, time.time()-t0, ax.controller.anticogging_valid, ac.pre_calibrated))
ax.requested_state = AXIS_STATE_IDLE
print("axis err=%d motor err=%d" % (ax.error, ax.motor.error))
