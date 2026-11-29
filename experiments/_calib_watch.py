import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv=0.0):
    try: return getattr(o,n)
    except Exception: return dv
d = odrive.find_any(timeout=15); ax = d.axis0
print("R before = %.4f" % ax.motor.config.phase_resistance)
ax.requested_state = AXIS_STATE_MOTOR_CALIBRATION
t0 = time.time(); peak = 0.0; rows=0
while time.time() - t0 < 2.0:
    i = abs(g(ax.motor.current_control,'Iq_measured'))
    j = abs(g(ax.motor.current_control,'Id_measured'))
    ib = abs(g(ax.motor.current_control,'Ibus'))
    peak = max(peak, i, j)
    if rows % 4 == 0:
        print("  t=%.2f state=%d Iq=%.2f Id=%.2f Ibus=%.2f" % (time.time()-t0, ax.current_state, i, j, ib))
    rows += 1
    time.sleep(0.02)
    if ax.current_state == AXIS_STATE_IDLE and time.time()-t0 > 0.5:
        break
print("peak |I| during calib = %.2f A" % peak)
print("state=%d err=%d  R after = %.4f" % (ax.current_state, ax.motor.error, ax.motor.config.phase_resistance))
