import sys, time, json, csv
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
d = odrive.find_any(timeout=15); ax = d.axis0
ax.motor.config.current_lim = 6.0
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
    ts=(tt[idx]-0.05)*1000 if idx is not None else 0.0
    return dict(os=(max(pos)-target)/deg*100, tr=tr, ts=ts, fin=pos[-1]-target,
                ipk=max(abs(r[3]) for r in rows), rows=rows)

def setg(pg,vg,vi,w=0.01):
    ax.controller.config.pos_gain=pg; ax.controller.config.vel_gain=vg
    ax.controller.config.vel_integrator_gain=vi
    ax.controller.config.enable_gain_scheduling=True
    ax.controller.config.gain_scheduling_width=w
    ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0

cfgs=[("55 w.01",55,0.028,0.12),("65 w.01",65,0.032,0.15),("75 w.01",75,0.036,0.18)]
res=[]
for name,pg,vg,vi in cfgs:
    setg(pg,vg,vi)
    a=measure(30.0); b=measure(90.0)
    if a is None or b is None: continue
    print("%-10s | 30deg %5.1f%% %3.0fms ts%4.0f fin%+5.2f | 90deg %5.1f%% %3.0fms ts%4.0f fin%+5.2f" % (
        name, a['os'],a['tr'],a['ts'],a['fin'], b['os'],b['tr'],b['ts'],b['fin']))
    res.append((name,pg,vg,vi,a,b))
# 选：超调 <=3% 且 90deg 最快
cand=[r for r in res if r[4]['os']<=3 and r[5]['os']<=3]
best = min(cand, key=lambda r:(r[4]['tr']+r[5]['tr'])/2) if cand else res[0]
print("PICK:", best[0])
json.dump({"name":best[0],"pg":best[1],"vg":best[2],"vi":best[3],"gw":0.01},
          open("../data/exp/best_cfg3.json","w"), indent=1)
for tag, r, deg in (("30",best[4],30.0),("90",best[5],90.0)):
    with open("../data/exp/final_step%s.csv"%tag,"w",newline="") as f:
        w=csv.writer(f); w.writerow(["t","pos_deg","vel","iq"]); w.writerows(r['rows'])
