import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv="NA"):
    try: return getattr(o,n)
    except Exception: return dv

d = odrive.find_any(timeout=15); ax = d.axis0
print("vbus = %.2f V   state=%d" % (d.vbus_voltage, ax.current_state))
print("err: axis=%d motor=%d drv=%s enc=%d ctrl=%d" % (
    ax.error, ax.motor.error, g(ax.motor,'drv_fault'), ax.encoder.error, ax.controller.error))
print("OV=%.1f UV=%.1f Ilim=%.1f is_ready=%s startup_cl=%s" % (
    d.config.dc_bus_overvoltage_trip_level, d.config.dc_bus_undervoltage_trip_level,
    ax.motor.config.current_lim, ax.encoder.is_ready, ax.config.startup_closed_loop_control))

d.config.dc_bus_overvoltage_trip_level = 32.0
d.config.dc_bus_undervoltage_trip_level = 18.0
ax.motor.config.current_lim = 6.0
ax.motor.config.current_lim_margin = 8.0
ax.controller.config.vel_limit = 90.0
ax.error = 0; ax.motor.error = 0; ax.encoder.error = 0; ax.controller.error = 0
time.sleep(0.3)
print("after fix: OV=%.1f UV=%.1f Ilim=%.1f  err axis=%d motor=%d" % (
    d.config.dc_bus_overvoltage_trip_level, d.config.dc_bus_undervoltage_trip_level,
    ax.motor.config.current_lim, ax.error, ax.motor.error))
try:
    d.save_configuration(); print("saved (reboot)")
except Exception as e:
    print("save ->", type(e).__name__)
