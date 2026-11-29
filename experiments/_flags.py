import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv="NA"):
    try: return getattr(o,n)
    except Exception: return dv
d = odrive.find_any(timeout=15); ax = d.axis0
print("state=%d axis_err=%d motor_err=%d enc_err=%d ctrl_err=%d" % (
    ax.current_state, ax.error, ax.motor.error, ax.encoder.error, ax.controller.error))
print("motor.is_calibrated=%s  pre_calibrated=%s" % (
    g(ax.motor,'is_calibrated'), g(ax.motor.config,'pre_calibrated')))
print("encoder.is_ready=%s  enc.pre_calibrated=%s" % (
    ax.encoder.is_ready, g(ax.encoder.config,'pre_calibrated')))
print("R=%.4f L=%.2fuH" % (ax.motor.config.phase_resistance, ax.motor.config.phase_inductance*1e6))
