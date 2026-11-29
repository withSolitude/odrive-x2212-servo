import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *

def g(o, n, d="N/A"):
    try: return getattr(o, n)
    except Exception: return d

d = odrive.find_any(timeout=15); ax = d.axis0
print("axis0: arm=%s drv_fault=%s therm=%s" % (g(ax.motor,'is_armed'), g(ax.motor,'drv_fault'),
      g(g(ax,'fet_thermistor'),'temperature')))
print("axis1 err=%d arm=%s enc_ready=%s" % (d.axis1.error, g(d.axis1.motor,'is_armed'), d.axis1.encoder.is_ready))
ax.motor.config.torque_constant = 0.008438
ax.motor.config.current_lim = 2.4
ax.controller.config.control_mode = CONTROL_MODE_TORQUE_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
time.sleep(0.3)
print("state=%d err=%d armed=%s" % (ax.current_state, ax.error, g(ax.motor,'is_armed')))
ax.controller.input_torque = 0.008
for k in range(5):
    time.sleep(0.1)
    c = ax.motor.current_control
    print("t=%.1f vbus=%.2f ibus=%s Iq_sp=%s Iq=%.3f Id=%.3f intq=%s modq=%s" % (
        (k+1)*0.1, d.vbus_voltage, g(d,'ibus','NA'), g(c,'Iq_setpoint','NA'),
        c.Iq_measured, c.Id_measured, g(c,'v_current_control_integral_q','NA'), g(c,'mod_q','NA')))
ax.controller.input_torque = 0.0
ax.requested_state = AXIS_STATE_IDLE
