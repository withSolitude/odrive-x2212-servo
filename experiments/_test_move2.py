import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, ".")
import odrive_common as oc
from odrive.enums import *

d, ax = oc.connect()
oc.apply(ax)
print("运行时配置: Kt=%.6f pos=%.1f vel=%.4f veli=%.2f Ilim=%.1f" % (
    ax.motor.config.torque_constant, ax.controller.config.pos_gain,
    ax.controller.config.vel_gain, ax.controller.config.vel_integrator_gain,
    ax.motor.config.current_lim))
print("闭环:", oc.close_loop(ax), "state=", ax.current_state, "err=", ax.error)

p0 = ax.encoder.pos_estimate
ax.controller.input_pos = p0
time.sleep(0.2)
for deg in (2.0,):
    ax.controller.input_pos = p0 + deg/360.0
    for k in range(8):
        time.sleep(0.1)
        print("  t=%.1f pos=%.3f deg err=%.3f iq=%.3f vel=%.2f" % (
            (k+1)*0.1, ax.encoder.pos_estimate*360,
            (ax.controller.input_pos-ax.encoder.pos_estimate)*360,
            ax.motor.current_control.Iq_measured, ax.encoder.vel_estimate))
oc.idle(ax)
print("now %.3f deg" % (ax.encoder.pos_estimate*360))
