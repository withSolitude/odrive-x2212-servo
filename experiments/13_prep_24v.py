import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv="NA"):
    try: return getattr(o,n)
    except Exception: return dv
d = odrive.find_any(timeout=15); ax = d.axis0
ax.requested_state = AXIS_STATE_IDLE
time.sleep(0.2)
print("before: OV=%.1f UV=%.1f Ilim=%.1f vel_limit=%.0f vbus=%.2f" % (
    d.config.dc_bus_overvoltage_trip_level, d.config.dc_bus_undervoltage_trip_level,
    ax.motor.config.current_lim, ax.controller.config.vel_limit, d.vbus_voltage))

d.config.dc_bus_overvoltage_trip_level = 32.0
d.config.dc_bus_undervoltage_trip_level = 18.0
ax.motor.config.current_lim = 6.0
ax.motor.config.current_lim_margin = 8.0
ax.motor.config.calibration_current = 3.0
ax.controller.config.vel_limit = 90.0
ax.controller.config.pos_gain = 20.0
ax.controller.config.vel_gain = 0.010
ax.controller.config.vel_integrator_gain = 0.10
ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0
print("set: OV=32 UV=18 Ilim=6 vel_limit=90")
try:
    d.save_configuration(); print("saved")
except Exception as e:
    print("save ->", type(e).__name__)
time.sleep(7)
try:
    d2 = odrive.find_any(timeout=15); a2 = d2.axis0
    print("after boot: OV=%.1f UV=%.1f Ilim=%.1f vbus=%.2f state=%d err=%d" % (
        d2.config.dc_bus_overvoltage_trip_level, d2.config.dc_bus_undervoltage_trip_level,
        a2.motor.config.current_lim, d2.vbus_voltage, a2.current_state, a2.error))
except Exception as e:
    print("reconnect:", type(e).__name__)
