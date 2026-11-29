import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
d = odrive.find_any(timeout=15); ax = d.axis0
print("state=%d err axis=%d motor=%d enc=%d ctrl=%d" % (ax.current_state, ax.error, ax.motor.error, ax.encoder.error, ax.controller.error))
print("pos_estimate = %.5f turn  (%.2f deg)" % (ax.encoder.pos_estimate, ax.encoder.pos_estimate*360))
print("vel_estimate = %.4f turn/s" % ax.encoder.vel_estimate)
print("is_ready = %s   cpr = %d" % (ax.encoder.is_ready, ax.encoder.config.cpr))
print("shadow_count = %s  count_in_cpr = %s" % (
    getattr(ax.encoder,'shadow_count','NA'), getattr(ax.encoder,'count_in_cpr','NA')))
