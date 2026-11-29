import sys, time, csv
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv=0.0):
    try: return getattr(o,n)
    except Exception: return dv

d = odrive.find_any(timeout=15); ax = d.axis0
PG, VG, VI = 35.0, 0.018, 0.25
ax.motor.config.torque_constant = 0.008438
ax.motor.config.current_lim = 6.0
ax.motor.config.current_lim_margin = 8.0
ax.controller.config.pos_gain = PG
ax.controller.config.vel_gain = VG
ax.controller.config.vel_integrator_gain = VI
ax.controller.config.vel_limit = 90.0
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
ax.config.startup_closed_loop_control = False
ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0

def step(deg, fname):
    ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
    time.sleep(0.45)
    p0 = ax.encoder.pos_estimate
    ax.controller.input_pos = p0; time.sleep(0.4)
    t0=time.time(); rows=[]
    while time.time()-t0 < 1.2:
        t=time.time()-t0
        ax.controller.input_pos = p0 + (deg/360.0 if t > 0.05 else 0.0)
        rows.append((t, ax.encoder.pos_estimate*360, ax.encoder.vel_estimate, ax.motor.current_control.Iq_measured))
        if abs(ax.motor.current_control.Iq_measured) > 8: break
        time.sleep(0.002)
    ax.requested_state = AXIS_STATE_IDLE; time.sleep(0.25)
    start=p0*360; target=start+deg
    pos=[r[1] for r in rows]; tt=[r[0] for r in rows]
    def first(pred):
        for i,p in enumerate(pos):
            if pred(p): return tt[i]
        return float('nan')
    tr=(first(lambda p:p>=start+0.9*deg)-first(lambda p:p>=start+0.1*deg))*1000
    print("  %3.0f deg: 超调 %.1f%%  tr %.0f ms  Ipk %.2f A  Vpk %.2f  err %+.2f deg" % (
        deg, (max(pos)-target)/deg*100, tr, max(abs(r[3]) for r in rows),
        max(abs(r[2]) for r in rows), pos[-1]-target))
    with open("../data/exp/"+fname,"w",newline="") as f:
        w=csv.writer(f); w.writerow(["t","pos_deg","vel","iq"]); w.writerows(rows)

print("24V / 6A / pos=35 vel=0.018 veli=0.25")
step(30.0, "D1_step30_24v.csv")
step(90.0, "D2_step90_24v.csv")

print("saving config...")
try:
    d.save_configuration(); print("saved")
except Exception as e:
    print("save ->", type(e).__name__)
