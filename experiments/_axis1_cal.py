import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv=0.0):
    try: return getattr(o,n)
    except Exception: return dv
d = odrive.find_any(timeout=15); a1 = d.axis1
print("axis1 before: R=%.4f err=%d" % (a1.motor.config.phase_resistance, a1.error))
a1.motor.config.pole_pairs = 7
a1.motor.config.current_lim = 2.4
a1.motor.config.calibration_current = 1.8
a1.motor.config.resistance_calib_max_voltage = 2.0
a1.clear_errors()
time.sleep(0.2)
a1.requested_state = AXIS_STATE_MOTOR_CALIBRATION
t0=time.time(); peak=0; k=0
while time.time()-t0 < 2.0:
    i = abs(g(a1.motor.current_control,'Iq_measured')); j = abs(g(a1.motor.current_control,'Id_measured'))
    peak = max(peak,i,j)
    if k % 5 == 0:
        print("  t=%.2f state=%d Iq=%.3f Id=%.3f" % (time.time()-t0, a1.current_state, i, j))
    k+=1; time.sleep(0.02)
    if a1.current_state == AXIS_STATE_IDLE and time.time()-t0 > 0.4: break
print("axis1 peak |I| = %.2f A, err=%d, R=%.4f, L=%.2f uH" % (
    peak, a1.motor.error, a1.motor.config.phase_resistance, a1.motor.config.phase_inductance*1e6))
a1.requested_state = AXIS_STATE_IDLE
