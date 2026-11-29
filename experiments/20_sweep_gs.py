import sys, time, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
d = odrive.find_any(timeout=15); ax = d.axis0
ax.motor.config.current_lim = 6.0
ax.motor.config.current_lim_margin = 8.0
ax.controller.config.vel_limit = 90.0
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH

def measure(deg=90.0, dur=1.6, band=0.3):
    ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL; time.sleep(0.4)
    if ax.current_state != AXIS_STATE_CLOSED_LOOP_CONTROL: return None
    p0 = ax.encoder.pos_estimate
    ax.controller.input_pos = p0; time.sleep(0.35)
    t0=time.time(); rows=[]
    while time.time()-t0 < dur:
        t=time.time()-t0
        ax.controller.input_pos = p0 + (deg/360.0 if t > 0.05 else 0.0)
        rows.append((t, ax.encoder.pos_estimate*360, ax.encoder.vel_estimate, ax.motor.current_control.Iq_measured))
        if abs(ax.motor.current_control.Iq_measured) > 8: break
        time.sleep(0.002)
    ax.requested_state = AXIS_STATE_IDLE; time.sleep(0.2)
    start=p0*360; target=start+deg
    pos=[r[1] for r in rows]; tt=[r[0] for r in rows]
    def first(pred):
        for i,p in enumerate(pos):
            if pred(p): return tt[i]
        return float('nan')
    tr=(first(lambda p:p>=start+0.9*deg)-first(lambda p:p>=start+0.1*deg))*1000
    idx=None
    for i,p in enumerate(pos):
        if abs(p-target) > band: idx=i
    ts = (tt[idx]-0.05)*1000 if idx is not None else 0.0
    return dict(os=(max(pos)-target)/deg*100, tr=tr, ts=ts, fin=pos[-1]-target,
                ipk=max(abs(r[3]) for r in rows), rows=rows)

def setg(pg, vg, vi, gw, gs=True):
    ax.controller.config.pos_gain = pg
    ax.controller.config.vel_gain = vg
    ax.controller.config.vel_integrator_gain = vi
    ax.controller.config.enable_gain_scheduling = gs
    ax.controller.config.gain_scheduling_width = gw
    ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0

cfgs = [("55/28/120 w.01",55,0.028,0.12,0.01),
        ("55/28/120 w.02",55,0.028,0.12,0.02),
        ("55/28/120 w.05",55,0.028,0.12,0.05),
        ("65/32/150 w.02",65,0.032,0.15,0.02),
        ("45/22/200 w.03",45,0.022,0.20,0.03)]
print("%-16s | %-26s | %-26s" % ("config","30deg os/tr/ts/fin","90deg os/tr/ts/fin"))
best=None
for name,pg,vg,vi,gw in cfgs:
    setg(pg,vg,vi,gw)
    a=measure(30.0); b=measure(90.0)
    if a is None or b is None: print(name,"fail"); continue
    print("%-16s | %5.1f%% %3.0f %4.0f %+5.2f | %5.1f%% %3.0f %4.0f %+5.2f" % (
        name, a['os'],a['tr'],a['ts'],a['fin'], b['os'],b['tr'],b['ts'],b['fin']))
    score = max(a['ts'],b['ts']) + 40*max(0,max(a['os'],b['os'])-1.5)
    if best is None or score < best[0]:
        best=(score,name,pg,vg,vi,gw,a,b)
if best:
    print("BEST: %s" % best[1])
    json.dump({"name":best[1],"pg":best[2],"vg":best[3],"vi":best[4],"gw":best[5]},
              open("../data/exp/best_cfg2.json","w"), indent=1)
    import csv
    for tag, r, deg in (("30",best[6],30.0),("90",best[7],90.0)):
        with open("../data/exp/best_step%s.csv"%tag,"w",newline="") as f:
            w=csv.writer(f); w.writerow(["t","pos_deg","vel","iq"]); w.writerows(r['rows'])
