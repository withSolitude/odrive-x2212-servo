import sys, time, csv, math
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv=0.0):
    try: return getattr(o,n)
    except Exception: return dv

time.sleep(3)
d = odrive.find_any(timeout=20); ax = d.axis0
print("vbus=%.2f state=%d err=%d is_ready=%s" % (d.vbus_voltage, ax.current_state, ax.error, ax.encoder.is_ready))
ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0
if not ax.encoder.is_ready:
    ax.motor.config.current_lim = 3.0
    ax.motor.config.calibration_current = 2.0
    try: ax.config.calibration_lockin.current = 2.0
    except Exception: pass
    ax.requested_state = AXIS_STATE_ENCODER_OFFSET_CALIBRATION
    t0=time.time()
    while time.time()-t0 < 25:
        if ax.current_state == AXIS_STATE_IDLE and time.time()-t0 > 0.5: break
        time.sleep(0.05)
    print("  calib: is_ready=%s enc_err=%d" % (ax.encoder.is_ready, ax.encoder.error))
if not ax.encoder.is_ready: sys.exit(1)

ax.motor.config.torque_constant = 0.008438
ax.motor.config.current_lim = 6.0
ax.motor.config.current_lim_margin = 8.0
ax.controller.config.vel_limit = 90.0
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH

def measure(deg=90.0):
    ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
    time.sleep(0.4)
    if ax.current_state != AXIS_STATE_CLOSED_LOOP_CONTROL: return None
    p0 = ax.encoder.pos_estimate
    ax.controller.input_pos = p0; time.sleep(0.35)
    t0=time.time(); rows=[]; ab=False
    while time.time()-t0 < 1.2:
        t=time.time()-t0
        ax.controller.input_pos = p0 + (deg/360.0 if t > 0.05 else 0.0)
        rows.append((t, ax.encoder.pos_estimate*360, ax.encoder.vel_estimate, ax.motor.current_control.Iq_measured))
        if abs(ax.motor.current_control.Iq_measured) > 8 or abs(ax.encoder.vel_estimate) > 40:
            ab=True; break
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
                vpk=max(abs(r[2]) for r in rows), fin=pos[-1]-target, ab=ab, rows=rows)

def setg(pg, vg, vi, gs=False, gw=0.02):
    ax.controller.config.pos_gain = pg
    ax.controller.config.vel_gain = vg
    ax.controller.config.vel_integrator_gain = vi
    try:
        ax.controller.config.enable_gain_scheduling = gs
        ax.controller.config.gain_scheduling_width = gw
    except Exception as e:
        print("   gs fail:", e)
    ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0

cfgs = [("base 35/18/250", 35, 0.018, 0.25, False),
        ("veli 120",       35, 0.018, 0.12, False),
        ("veli 60",        35, 0.018, 0.06, False),
        ("45/22/150",      45, 0.022, 0.15, False),
        ("55/28/120",      55, 0.028, 0.12, False),
        ("35+GS",          35, 0.018, 0.25, True)]
print("%-16s %-22s %-22s" % ("config","30deg (os/tr/fin)","90deg (os/tr/fin)"))
result=[]
for name, pg, vg, vi, gs in cfgs:
    setg(pg, vg, vi, gs)
    a = measure(30.0); b = measure(90.0)
    if a is None or b is None:
        print("%-16s 闭环失败" % name); continue
    print("%-16s %5.1f%% %4.0fms %+5.2f %s   %5.1f%% %4.0fms %+5.2f %s" % (
        name, a['os'], a['tr'], a['fin'], "AB" if a['ab'] else "  ",
        b['os'], b['tr'], b['fin'], "AB" if b['ab'] else "  "))
    result.append((name, pg, vg, vi, gs, a, b))
import json
json.dump([(r[0],r[1],r[2],r[3],r[4],r[5]['os'],r[5]['tr'],r[5]['fin'],r[6]['os'],r[6]['tr'],r[6]['fin']) for r in result],
          open("../data/exp/sweep1.json","w"), indent=1)
