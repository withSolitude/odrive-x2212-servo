import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
d = odrive.find_any(timeout=15); ax = d.axis0
print("state=%d  axis_err=%d motor_err=%d enc_err=%d is_ready=%s" % (
    ax.current_state, ax.error, ax.motor.error, ax.encoder.error, ax.encoder.is_ready))
print("Ilim=%.1f  pos_gain=%.1f vel_gain=%.4f vel_int=%.2f  vel_limit=%.0f" % (
    ax.motor.config.current_lim, ax.controller.config.pos_gain, ax.controller.config.vel_gain,
    ax.controller.config.vel_integrator_gain, ax.controller.config.vel_limit))
print("startup_closed_loop=%s" % ax.config.startup_closed_loop_control)
print("pos=%.2f deg  iq=%.3f" % (ax.encoder.pos_estimate*360, ax.motor.current_control.Iq_measured))
ax.requested_state = AXIS_STATE_IDLE
print("-> IDLE ok")
