import sys, time, csv, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv=0.0):
    try: return getattr(o,n)
    except Exception: return dv

d = odrive.find_any(timeout=15); ax = d.axis0
ax.motor.config.torque_constant = 0.008438
ax.motor.config.current_lim = 2.0
ax.motor.config.current_lim_margin = 2.0
ax.controller.config.pos_gain = 20.0
ax.controller.config.vel_gain = 0.010
ax.controller.config.vel_integrator_gain = 0.10
ax.controller.config.vel_limit = 20.0
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0
ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
time.sleep(0.5)
if ax.current_state != AXIS_STATE_CLOSED_LOOP_CONTROL:
    print("闭环失败 err=%d" % ax.error); sys.exit(1)

p0 = ax.encoder.pos_estimate
ax.controller.input_pos = p0
time.sleep(0.4)
rows = []
t0 = time.time()
ax.controller.input_pos = p0 + 10.0/360.0
while time.time()-t0 < 1.2:
    rows.append((time.time()-t0, ax.encoder.pos_estimate*360, ax.encoder.vel_estimate,
                 ax.motor.current_control.Iq_measured))
    if abs(ax.motor.current_control.Iq_measured) > 2.5 or abs(ax.encoder.vel_estimate) > 5:
        ax.requested_state = AXIS_STATE_IDLE; print("!! 异常中止"); break
    time.sleep(0.002)
ax.requested_state = AXIS_STATE_IDLE

target = (p0+10.0/360.0)*360; start = p0*360
pos = [r[1] for r in rows]; tt = [r[0] for r in rows]
peak = max(pos); os_pct = (peak-target)/10.0*100
def first(pred):
    for i,p in enumerate(pos):
        if pred(p): return tt[i]
    return float('nan')
tr = first(lambda p: p >= start+9.0) - first(lambda p: p >= start+1.0)
print("起始 %.2f deg  目标 %.2f deg  峰值 %.2f deg" % (start, target, peak))
print("超调 %.1f%%   上升时间(10-90%%) %.0f ms   峰值电流 %.2f A   峰值速度 %.2f turn/s" % (
    os_pct, tr*1000, max(abs(r[3]) for r in rows), max(abs(r[2]) for r in rows)))
print("终值误差 %.3f deg" % (pos[-1]-target))

os.makedirs("../data/exp", exist_ok=True)
with open("../data/exp/step10.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["t","pos_deg","vel","iq"]); w.writerows(rows)
print("samples", len(rows))
