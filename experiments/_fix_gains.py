import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
d = odrive.find_any(timeout=15); ax = d.axis0
ax.requested_state = AXIS_STATE_IDLE
time.sleep(0.3)
# 圈制：Ng = N_rad * 2*pi
ax.controller.config.vel_gain = 0.00314 * 6.2831853
ax.controller.config.vel_integrator_gain = 0.0987 * 6.2831853
ax.controller.config.pos_gain = 37.7
print("vel_gain=%.5f  vel_int=%.4f  pos_gain=%.1f" % (
    ax.controller.config.vel_gain, ax.controller.config.vel_integrator_gain,
    ax.controller.config.pos_gain))
d.save_configuration()
