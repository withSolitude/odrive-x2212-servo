import sys, time, csv
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv=0.0):
    try: return getattr(o,n)
    except Exception: return dv

d = odrive.find_any(timeout=15); ax = d.axis0
ax.motor.config.torque_constant = 0.008438
ax.motor.config.current_lim = 6.0
ax.motor.config.current_lim_margin = 8.0
ax.controller.config.vel_limit = 90.0
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH

def run(pg, vg, vi, deg=90.0):
    ax.controller.config.pos_gain = pg
    ax.controller.config.vel_gain = vg
    ax.controller.config.vel_integrator_gain = vi
    ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0
    ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
    time.sleep(0.45)
    if ax.current_state != AXIS_STATE_CLOSED_LOOP_CONTROL:
        return None
    p0 = ax.encoder.pos_estimate
    ax.controller.input_pos = p0; time.sleep(0.35)
    t0=time.time(); rows=[]; aborted=False
    while time.time()-t0 < 1.2:
        t = time.time()-t0
        ax.controller.input_pos = p0 + (deg/360.0 if t > 0.05 else 0.0)
        rows.append((t, ax.encoder.pos_estimate*360, ax.encoder.vel_estimate, ax.motor.current_control.Iq_measured))
        if abs(ax.motor.current_control.Iq_measured) > 8.0:
            aborted=True; break
        time.sleep(0.002)
    ax.requested_state = AXIS_STATE_IDLE; time.sleep(0.2)
    start=p0*360; target=start+deg
    pos=[r[1] for r in rows]; tt=[r[0] for r in rows]
    def first(pred):
        for i,p in enumerate(pos):
            if pred(p): return tt[i]
        return float('nan')
    tr=(first(lambda p:p>=start+0.9*deg)-first(lambda p:p>=start+0.1*deg))*1000
    return dict(os=(max(pos)-target)/deg*100, tr=tr, ipk=max(abs(r[3]) for r in rows),
                vpk=max(abs(r[2]) for r in rows), fin=pos[-1]-target, ab=aborted, rows=rows)

best=None
for pg, vg, vi in [(20,0.010,0.10), (35,0.018,0.25), (50,0.025,0.40), (70,0.035,0.60)]:
    r = run(pg, vg, vi)
    if r is None:
        print("pos=%-4g vel=%-6.3f 闭环失败 err=%d" % (pg, vg, ax.error)); continue
    flag = " ABORT" if r['ab'] else ""
    print("pos=%-4g vel=%-6.3f veli=%-5.2f | 超调 %6.1f%%  tr %5.0f ms  Ipk %.2f A  Vpk %.2f  终值 %+6.2f%s" % (
        pg, vg, vi, r['os'], r['tr'], r['ipk'], r['vpk'], r['fin'], flag))
    if (best is None or (abs(r['os'])<6 and r['tr']<best[0])) and abs(r['os'])<8 and not r['ab']:
        best=(r['tr'], pg, vg, vi, r)
if best:
    tr, pg, vg, vi, r = best
    print("BEST: pos=%.0f vel=%.3f veli=%.2f  tr=%.0f ms  os=%.1f%%" % (pg, vg, vi, tr, r['os']))
    with open("../data/exp/C2_step90_tuned.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["t","pos_deg","vel","iq"]); w.writerows(r['rows'])
