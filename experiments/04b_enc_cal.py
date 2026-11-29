import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv="NA"):
    try: return getattr(o,n)
    except Exception: return dv

d = odrive.find_any(timeout=15); ax = d.axis0
print("encoder cfg: mode=%s cpr=%s use_index=%s pre_cal=%s offset=%s offset_float=%s calib_range=%s cs_pin=%s" % (
    g(ax.encoder.config,'mode'), ax.encoder.config.cpr, g(ax.encoder.config,'use_index'),
    g(ax.encoder.config,'pre_calibrated'), g(ax.encoder.config,'offset'),
    g(ax.encoder.config,'offset_float'), g(ax.encoder.config,'calib_range'),
    g(ax.encoder.config,'abs_spi_cs_gpio_pin')))
print("lockin: current=%s ramp=%s vel=%s accel=%s" % (
    g(ax.config.calibration_lockin,'current'), g(ax.config.calibration_lockin,'ramp_time'),
    g(ax.config.calibration_lockin,'ramp_distance'), g(ax.config.calibration_lockin,'accel')))

ax.error = 0; ax.motor.error = 0; ax.encoder.error = 0; ax.controller.error = 0
ax.motor.config.current_lim = 2.0
ax.motor.config.calibration_current = 1.5
try:
    ax.config.calibration_lockin.current = 1.5
    print("lockin current set -> 1.5 A")
except Exception as e:
    print("lockin set fail:", e)

print("== 编码器偏置标定（电机将转动约一圈）==")
ax.requested_state = AXIS_STATE_ENCODER_OFFSET_CALIBRATION
t0=time.time(); pmin=1e9; pmax=-1e9
while time.time()-t0 < 20:
    p = ax.encoder.pos_estimate
    pmin=min(pmin,p); pmax=max(pmax,p)
    if ax.current_state == AXIS_STATE_IDLE and time.time()-t0 > 0.5: break
    time.sleep(0.05)
print("   用时 %.1fs  enc_err=%d  axis_err=%d" % (time.time()-t0, ax.encoder.error, ax.error))
print("   is_ready=%s  offset=%s  pos=%.4f turn  转动范围 %.3f turn" % (
    ax.encoder.is_ready, g(ax.encoder.config,'offset'), ax.encoder.pos_estimate, pmax-pmin))
