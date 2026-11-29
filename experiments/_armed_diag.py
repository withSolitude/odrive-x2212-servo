import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv="NA"):
    try: return getattr(o,n)
    except Exception: return dv
d = odrive.find_any(timeout=15); ax = d.axis0
ax.motor.config.torque_constant = 0.008438
ax.motor.config.current_lim = 2.4
ax.controller.config.control_mode = CONTROL_MODE_TORQUE_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
print("armed_state(before)=%s motor_type=%s" % (g(ax.motor,'armed_state'), g(ax.motor.config,'motor_type')))
ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
time.sleep(0.3)
print("state=%d armed_state=%d" % (ax.current_state, g(ax.motor,'armed_state',-1)))
ax.controller.input_torque = 0.008
for k in range(4):
    time.sleep(0.1)
    c = ax.motor.current_control
    print("t=%.1f Iq_sp=%.2f Iq=%.3f | eff_lim=%.2f max_allowed=%.2f | va=%.3f vb=%.3f | Ibus=%.2f | p_gain=%.5f i_gain=%.2f" % (
        (k+1)*0.1, g(c,'Iq_setpoint',0), c.Iq_measured, g(ax.motor,'effective_current_lim',0),
        g(c,'max_allowed_current',0), g(c,'final_v_alpha',0), g(c,'final_v_beta',0),
        g(c,'Ibus',0), g(c,'p_gain',0), g(c,'i_gain',0)))
ax.controller.input_torque = 0.0
ax.requested_state = AXIS_STATE_IDLE
