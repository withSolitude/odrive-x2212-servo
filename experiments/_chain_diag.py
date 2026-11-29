import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *

def g(o, name, default="N/A"):
    try: return getattr(o, name)
    except Exception: return default

d = odrive.find_any(timeout=15); ax = d.axis0
print("state=%d motor.cal=%s enc.ready=%s" % (ax.current_state, g(ax.motor,'is_calibrated'), ax.encoder.is_ready))
print("input_mode=%s control_mode=%s watchdog=%s" % (
    g(ax.controller.config,'input_mode'), g(ax.controller.config,'control_mode'), g(ax.config,'enable_watchdog')))
ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
time.sleep(0.4)
print("after CL -> state=%d err=%d" % (ax.current_state, ax.error))
print("pos_setpoint=%s vel_setpoint=%s torque_setpoint=%s" % (
    g(ax.controller,'pos_setpoint'), g(ax.controller,'vel_setpoint'), g(ax.controller,'torque_setpoint')))
p0 = ax.encoder.pos_estimate
ax.controller.input_pos = p0 + 2.0/360.0
for k in range(6):
    time.sleep(0.1)
    print("t=%.1f pos_sp=%s vel_sp=%s trq_sp=%s pos=%.4f vel=%.3f iq=%.3f state=%d" % (
        (k+1)*0.1, g(ax.controller,'pos_setpoint'), g(ax.controller,'vel_setpoint'), g(ax.controller,'torque_setpoint'),
        ax.encoder.pos_estimate*360, ax.encoder.vel_estimate, ax.motor.current_control.Iq_measured, ax.current_state))
ax.requested_state = AXIS_STATE_IDLE
