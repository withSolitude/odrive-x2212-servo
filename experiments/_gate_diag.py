import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
d = odrive.find_any(timeout=15); ax = d.axis0
def g(o,n,dv="NA"):
    try: return getattr(o,n)
    except Exception: return dv
print("motor attrs:", [a for a in dir(ax.motor) if not a.startswith('_')])
gd = g(ax.motor, 'gate_driver', None)
if gd:
    print("gate_driver attrs:", [a for a in dir(gd) if not a.startswith('_')])
    for f in ('drv_fault','status_reg_1','status_reg_2','control_reg_1','control_reg_2'):
        print("  ", f, "=", g(gd, f))
print("current_control attrs:", [a for a in dir(ax.motor.current_control) if not a.startswith('_')])
print("motor.error=%d axis.error=%d" % (ax.motor.error, ax.error))
print("enable_current_control?", g(ax.motor.current_control,'enable_current_control'))
print("vbus=%.2f ibus=%s" % (d.vbus_voltage, g(d,'ibus')))
