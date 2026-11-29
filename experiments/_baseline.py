import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
d = odrive.find_any(timeout=15); ax = d.axis0
print("axis0 state=%d err=%d motor_err=%d enc_err=%d" % (ax.current_state, ax.error, ax.motor.error, ax.encoder.error))
print("pos_estimate = %.6f turn  (%.2f deg)" % (ax.encoder.pos_estimate, ax.encoder.pos_estimate*360))
print("vel_estimate = %.4f turn/s" % ax.encoder.vel_estimate)
print("phase_meas  B=%.3f C=%.3f  (A 由 B+C 推出)" % (ax.motor.current_meas_phB, ax.motor.current_meas_phC))
print("DC_calib    B=%.4f C=%.4f" % (ax.motor.DC_calib_phB, ax.motor.DC_calib_phC))
