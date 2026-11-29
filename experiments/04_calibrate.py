import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv=0.0):
    try: return getattr(o,n)
    except Exception: return dv

d = odrive.find_any(timeout=15); ax = d.axis0
ax.error = 0; ax.motor.error = 0; ax.encoder.error = 0; ax.controller.error = 0
ax.motor.config.current_lim = 0.5
ax.motor.config.calibration_current = 0.4

print("== 1) 电机标定（测 R/L，不转）==")
ax.requested_state = AXIS_STATE_MOTOR_CALIBRATION
t0 = time.time(); peak = 0.0
while time.time() - t0 < 15:
    peak = max(peak, abs(g(ax.motor.current_control,'Iq_measured')), abs(g(ax.motor.current_control,'Id_measured')))
    if ax.current_state == AXIS_STATE_IDLE and time.time() - t0 > 0.4:
        break
    time.sleep(0.02)
print("   用时 %.1fs  峰值电流 %.3f A  motor_err=%d" % (time.time()-t0, peak, ax.motor.error))
print("   R = %.4f ohm   L = %.2f uH" % (ax.motor.config.phase_resistance, ax.motor.config.phase_inductance*1e6))
if ax.motor.error != 0:
    print("   电机标定失败，停止"); sys.exit(1)

print("== 2) 编码器偏置标定（电机会慢慢转）==")
ax.requested_state = AXIS_STATE_ENCODER_OFFSET_CALIBRATION
t0 = time.time()
while time.time() - t0 < 25:
    if ax.current_state == AXIS_STATE_IDLE and time.time() - t0 > 0.5:
        break
    time.sleep(0.05)
print("   用时 %.1fs  enc_err=%d  is_ready=%s  offset=%.2f" % (
    time.time()-t0, ax.encoder.error, ax.encoder.is_ready,
    g(ax.encoder.config,'offset',-1)))
print("   pos=%.4f turn  axis_err=%d" % (ax.encoder.pos_estimate, ax.error))
