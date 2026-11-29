import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *

def g(o, n, d="N/A"):
    try: return getattr(o, n)
    except Exception: return d

d = odrive.find_any(timeout=15); ax = d.axis0
ax.motor.config.torque_constant = 0.008438
ax.motor.config.current_lim = 2.4
ax.motor.config.current_lim_margin = 2.4
ax.controller.config.pos_gain = 37.7
ax.controller.config.vel_gain = 0.0197
ax.controller.config.vel_integrator_gain = 0.62
ax.controller.config.vel_limit = 60.0
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
time.sleep(0.3)
print("cfg: mode=%s input=%s Ilim=%.2f R=%.4f L=%.1fuH" % (
    g(ax.controller.config,'control_mode'), g(ax.controller.config,'input_mode'),
    ax.motor.config.current_lim, ax.motor.config.phase_resistance, ax.motor.config.phase_inductance*1e6))
ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
time.sleep(0.4)
p0 = ax.encoder.pos_estimate
ax.controller.input_pos = p0 + 5.0/360.0
for k in range(5):
    time.sleep(0.1)
    c = ax.motor.current_control
    print("t=%.1f err=%.2fdeg  Iq_sp=%.3f Iq_meas=%.3f Id_meas=%.3f  Vq=%.3f state=%d err_axis=%d" % (
        (k+1)*0.1, (ax.controller.input_pos-p0)*360,
        g(c,'Iq_setpoint',float('nan')), c.Iq_measured, c.Id_measured,
        g(c,'Vq_setpoint',float('nan')), ax.current_state, ax.error))
ax.requested_state = AXIS_STATE_IDLE
