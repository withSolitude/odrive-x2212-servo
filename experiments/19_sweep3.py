import sys, time, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv=0.0):
    try: return getattr(o,n)
    except Exception: return dv

d = odrive.find_any(timeout=15); ax = d.axis0
ax.motor.config.current_lim = 6.0
ax.motor.config.current_lim_margin = 8.0
ax.controller.config.vel_limit = 90.0
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH

def measure(deg=90.0, dur=2.0):
    ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL; time.sleep(0.4)
    if ax.current_state != AXIS_STATE_CLOSED_LOOP_CONTROL: return None
    p0 = ax.encoder.pos_estimate
    ax.controller.input_pos = p0; time.sleep(0.35)
    t0=time.time(); rows=[]; ab=False
    while time.time()-t0 < dur:
        t=time.time()-t0
        ax.controller.input_pos = p0 + (deg/360.0 if t > 0.05 else 0.0)
        rows.append((t, ax.encoder.pos_estimate*360, ax.encoder.vel_estimate, ax.motor.current_control.Iq_measured))
        if abs(ax.motor.current_control.Iq_measured) > 8: ab=True; break
        time.sleep(0.002)
    ax.requested_state = AXIS_STATE_IDLE; time.sleep(0.2)
    start=p0*360; target=start+deg
    pos=[r[1] for r in rows]; tt=[r[0] for r in rows]
    def first(pred):
        for i,p in enumerate(pos):
            if pred(p): return tt[i]
        return float('nan')
    tr=(first(lambda p:p>=start+0.9*deg)-first(lambda p:p>=start+0.1*deg))*1000
    # 调节时间：最后一次超出 +-0.5deg
    idx=None
    for i,p in enumerate(pos):
        if abs(p-target) > 0.5: idx=i
    ts = (tt[idx]-0.05)*1000 if idx is not None else 0.0
    return dict(os=(max(pos)-target)/deg*100, tr=tr, ts=ts,
                ipk=max(abs(r[3]) for r in rows), fin=pos[-1]-target, ab=ab)

def setg(pg, vg, vi, gs=False, gw=0.02):
    ax.controller.config.pos_gain = pg
    ax.controller.config.vel_gain = vg
    ax.controller.config.vel_integrator_gain = vi
    try:
        ax.controller.config.enable_gain_scheduling = gs
        ax.controller.config.gain_scheduling_width = gw
    except Exception: pass
    ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0

cfgs = [("55/28/120", 55,0.028,0.12,False),
        ("55/28/200", 55,0.028,0.20,False),
        ("65/32/150", 65,0.032,0.15,False),
        ("75/36/150", 75,0.036,0.15,False),
        ("55/28/120+GS", 55,0.028,0.12,True),
        ("45/22/200", 45,0.022,0.20,False)]
print("%-16s | %-24s | %-24s" % ("config","30deg os/tr/ts","90deg os/tr/ts"))
best=None
for name, pg, vg, vi, gs in cfgs:
    setg(pg, vg, vi, gs)
    a = measure(30.0); b = measure(90.0)
    if a is None or b is None:
        print("%-16s 失败" % name); continue
    print("%-16s | %5.1f%% %3.0f %5.0f %+5.2f | %5.1f%% %3.0f %5.0f %+5.2f" % (
        name, a['os'],a['tr'],a['ts'],a['fin'], b['os'],b['tr'],b['ts'],b['fin']))
    score = max(a['ts'], b['ts']) + 3*max(0, max(a['os'],b['os'])-3)*100
    if best is None or score < best[0]:
        best = (score, name, pg, vg, vi, gs, a, b)
if best:
    print("BEST: %s (30deg %.0f ms / 90deg %.0f ms, os %.1f%%/%.1f%%)" % (
        best[1], best[6]['tr'], best[7]['tr'], best[6]['os'], best[7]['os']))
    json.dump({"name":best[1],"pg":best[2],"vg":best[3],"vi":best[4],"gs":best[5]},
              open("../data/exp/best_cfg.json","w"), indent=1)
