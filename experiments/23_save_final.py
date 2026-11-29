import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
d = odrive.find_any(timeout=15); ax = d.axis0
ax.requested_state = AXIS_STATE_IDLE; time.sleep(0.2)
ax.motor.config.current_lim = 6.0
ax.motor.config.current_lim_margin = 8.0
ax.controller.config.pos_gain = 65.0
ax.controller.config.vel_gain = 0.032
ax.controller.config.vel_integrator_gain = 0.15
ax.controller.config.enable_gain_scheduling = True
ax.controller.config.gain_scheduling_width = 0.01
ax.controller.config.vel_limit = 90.0
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
ax.config.startup_closed_loop_control = False
ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0
try:
    d.save_configuration(); print("saved")
except Exception as e:
    print("save ->", type(e).__name__)
