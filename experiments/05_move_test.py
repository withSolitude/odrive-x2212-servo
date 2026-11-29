import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv=0.0):
    try: return getattr(o,n)
    except Exception: return dv

d = odrive.find_any(timeout=15); ax = d.axis0
ax.motor.config.torque_constant = 0.008438
ax.motor.config.current_lim = 1.5
ax.motor.config.current_lim_margin = 1.5
ax.controller.config.pos_gain = 20.0
ax.controller.config.vel_gain = 0.010
ax.controller.config.vel_integrator_gain = 0.10
ax.controller.config.vel_limit = 10.0
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
ax.error = 0; ax.motor.error = 0; ax.encoder.error = 0; ax.controller.error = 0
print("ready=%s  Ilim=%.1f  pos=%.1f vel=%.3f veli=%.2f" % (
    ax.encoder.is_ready, ax.motor.config.current_lim, ax.controller.config.pos_gain,
    ax.controller.config.vel_gain, ax.controller.config.vel_integrator_gain))

ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
time.sleep(0.5)
print("state=%d err axis=%d motor=%d enc=%d" % (ax.current_state, ax.error, ax.motor.error, ax.encoder.error))
if ax.current_state != AXIS_STATE_CLOSED_LOOP_CONTROL:
    sys.exit(1)

p0 = ax.encoder.pos_estimate
ax.controller.input_pos = p0
t0 = time.time(); ok = True
while time.time()-t0 < 0.4:
    i = abs(ax.motor.current_control.Iq_measured); v = abs(ax.encoder.vel_estimate)
    if i > 1.8 or v > 3: print("!! 保持阶段异常 i=%.2f v=%.2f" % (i,v)); ok=False; break
    time.sleep(0.01)
print("保持 0.4s: iq=%.3f pos=%.3f deg  ok=%s" % (
    ax.motor.current_control.Iq_measured, ax.encoder.pos_estimate*360, ok))

ax.controller.input_pos = p0 + 2.0/360.0
t0 = time.time(); rows=[]
while time.time()-t0 < 0.8:
    i = ax.motor.current_control.Iq_measured; v = ax.encoder.vel_estimate
    rows.append((time.time()-t0, ax.encoder.pos_estimate*360, v, i))
    if abs(i) > 2.0 or abs(v) > 3:
        ax.requested_state = AXIS_STATE_IDLE
        print("!! 运动阶段异常 -> IDLE  i=%.2f v=%.2f" % (i,v)); ok=False; break
    time.sleep(0.005)
if ok:
    print("移动后 pos=%.3f deg (目标 %.3f)  iq=%.3f  max|iq|=%.2f  max|v|=%.2f" % (
        ax.encoder.pos_estimate*360, (p0+2.0/360.0)*360,
        ax.motor.current_control.Iq_measured, max(abs(r[3]) for r in rows), max(abs(r[2]) for r in rows)))
    ax.controller.input_pos = p0
    time.sleep(0.5)
    print("回位 pos=%.3f deg (目标 %.3f)" % (ax.encoder.pos_estimate*360, p0*360))
ax.requested_state = AXIS_STATE_IDLE
print("最终 state=%d err=%d" % (ax.current_state, ax.error))
