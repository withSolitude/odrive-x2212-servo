import sys, time, csv, os, math
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv=0.0):
    try: return getattr(o,n)
    except Exception: return dv

def setup(ax, ilim):
    ax.motor.config.torque_constant = 0.008438
    ax.motor.config.current_lim = ilim
    ax.motor.config.current_lim_margin = ilim + 2
    ax.controller.config.pos_gain = 20.0
    ax.controller.config.vel_gain = 0.010
    ax.controller.config.vel_integrator_gain = 0.10
    ax.controller.config.vel_limit = 20.0
    ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
    ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
    ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0

def loop(ax, dur, ref_fn, t0):
    rows=[]
    while True:
        t = time.time()-t0
        if t > dur: break
        ax.controller.input_pos = ref_fn(t)
        rows.append((t, ax.encoder.pos_estimate*360, ax.encoder.vel_estimate,
                     ax.motor.current_control.Iq_measured, ax.controller.input_pos*360))
        if abs(ax.motor.current_control.Iq_measured) > 12:
            print("!! overcurrent abort"); ax.requested_state = AXIS_STATE_IDLE; break
        time.sleep(0.002)
    return rows

d = odrive.find_any(timeout=15); ax = d.axis0
os.makedirs("../data/exp", exist_ok=True)

# ---------- A1 30deg step, 8A ----------
setup(ax, 8.0)
ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
time.sleep(0.4)
if ax.current_state != AXIS_STATE_CLOSED_LOOP_CONTROL: print("闭环失败"); sys.exit(1)
p0 = ax.encoder.pos_estimate
ax.controller.input_pos = p0; time.sleep(0.4)
t0 = time.time()
rows = loop(ax, 1.5, lambda t: p0 + (30.0/360.0 if t > 0.05 else 0.0), t0)
ax.requested_state = AXIS_STATE_IDLE
start, target = p0*360, p0*360+30.0
pos = [r[1] for r in rows]; tt=[r[0] for r in rows]
peak = max(pos); os_pct = (peak-target)/30*100
def first(pred):
    for i,p in enumerate(pos):
        if pred(p): return tt[i]
    return float('nan')
tr = (first(lambda p: p>=start+27)-first(lambda p: p>=start+3))*1000
final = pos[-1]
print("[A1] 30deg step: 超调 %.1f%%  上升(10-90%%) %.0f ms  终值误差 %.2f deg  Ipk %.2f A  Vpk %.2f" % (
    os_pct, tr, final-target, max(abs(r[3]) for r in rows), max(abs(r[2]) for r in rows)))
with open("../data/exp/A1_step30.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["t","pos_deg","vel","iq","ref_deg"]); w.writerows(rows)

# ---------- A2 sine 0.5Hz +-15deg, 4A ----------
setup(ax, 4.0)
ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL; time.sleep(0.4)
p0 = ax.encoder.pos_estimate
A, fq = 15.0, 0.5
t0 = time.time()
rows = loop(ax, 5.0, lambda t: p0 + (A*math.sin(2*math.pi*fq*t))/360.0, t0)
ax.requested_state = AXIS_STATE_IDLE
m = [r for r in rows if r[0] > 1.0]
err = [r[4]-r[1] for r in m]
rms = math.sqrt(sum(e*e for e in err)/len(err))
print("[A2] sine %.1fHz +-%.0fdeg: 跟踪误差 RMS %.2f deg  最大 %.2f deg  Ipk %.2f A" % (
    fq, A, rms, max(abs(e) for e in err), max(abs(r[3]) for r in rows)))
with open("../data/exp/A2_sine.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["t","pos_deg","vel","iq","ref_deg"]); w.writerows(rows)

# ---------- A3 low speed 10 r/min, 4A ----------
setup(ax, 4.0)
ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL; time.sleep(0.4)
p0 = ax.encoder.pos_estimate
v = 10.0/60.0   # turn/s
t0 = time.time()
rows = loop(ax, 6.0, lambda t: p0 + v*t, t0)
ax.requested_state = AXIS_STATE_IDLE
m = [r for r in rows if r[0] > 1.5]
vel = [r[2] for r in m]
wref = v
pp = (max(vel)-min(vel))
rmsv = math.sqrt(sum((x-wref)**2 for x in vel)/len(vel))
print("[A3] 10 r/min: 平均转速 %.1f r/min  速度纹波 pp %.1f%%  RMS %.1f%%  Ipk %.2f A" % (
    (sum(vel)/len(vel))*60, 100*pp/wref, 100*rmsv/wref, max(abs(r[3]) for r in rows)))
with open("../data/exp/A3_low10.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["t","pos_deg","vel","iq","ref_deg"]); w.writerows(rows)
print("done")
