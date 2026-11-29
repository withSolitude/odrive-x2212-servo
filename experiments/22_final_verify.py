import sys, time, math, csv, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
d = odrive.find_any(timeout=15); ax = d.axis0
PG,VG,VI,GW = 65.0, 0.032, 0.15, 0.01
ax.motor.config.torque_constant = 0.008438
ax.motor.config.current_lim = 6.0
ax.motor.config.current_lim_margin = 8.0
ax.controller.config.pos_gain = PG
ax.controller.config.vel_gain = VG
ax.controller.config.vel_integrator_gain = VI
ax.controller.config.enable_gain_scheduling = True
ax.controller.config.gain_scheduling_width = GW
ax.controller.config.vel_limit = 90.0
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0
ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
time.sleep(0.5)
print("state=%d err=%d" % (ax.current_state, ax.error))

# ---- 180 度阶跃 ----
p0 = ax.encoder.pos_estimate
ax.controller.input_pos = p0; time.sleep(0.4)
t0=time.time(); rows=[]
while time.time()-t0 < 2.0:
    t=time.time()-t0
    ax.controller.input_pos = p0 + (180.0/360.0 if t>0.05 else 0.0)
    rows.append((t, ax.encoder.pos_estimate*360, ax.encoder.vel_estimate, ax.motor.current_control.Iq_measured))
    time.sleep(0.002)
start=p0*360; target=start+180
pos=[r[1] for r in rows]; tt=[r[0] for r in rows]
def first(pred):
    for i,p in enumerate(pos):
        if pred(p): return tt[i]
    return float('nan')
tr=(first(lambda p:p>=start+162)-first(lambda p:p>=start+18))*1000
print("[180deg] 超调 %.1f%%  tr %.0f ms  Ipk %.2f A  终值误差 %+.2f deg" % (
    (max(pos)-target)/180*100, tr, max(abs(r[3]) for r in rows), pos[-1]-target))
with open("../data/exp/final_step180.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["t","pos_deg","vel","iq"]); w.writerows(rows)

# ---- 正弦：无前馈 / 有前馈 ----
A, fq = 15.0, 0.5
def sine(use_ff, dur=6.0):
    p0 = ax.encoder.pos_estimate
    ax.controller.input_pos = p0; ax.controller.input_vel = 0.0
    time.sleep(0.5)
    t0=time.time(); err=[]; rows=[]
    while time.time()-t0 < dur:
        t=time.time()-t0
        th = A*math.sin(2*math.pi*fq*t)/360.0
        ax.controller.input_pos = p0 + th
        if use_ff:
            ax.controller.input_vel = (A*2*math.pi*fq*math.cos(2*math.pi*fq*t))/360.0
        rows.append((t, ax.encoder.pos_estimate*360, (p0+th)*360, ax.motor.current_control.Iq_measured))
        if t > 1.5: err.append((ax.encoder.pos_estimate - (p0+th))*360.0)
        time.sleep(0.002)
    ax.controller.input_vel = 0.0
    rms = math.sqrt(sum(e*e for e in err)/len(err))
    return rms, max(abs(e) for e in err), rows

r0, m0, rows0 = sine(False)
r1, m1, rows1 = sine(True)
print("[sine] 无前馈 RMS %.2f deg (max %.2f) | 有前馈 RMS %.2f deg (max %.2f)" % (r0,m0,r1,m1))
with open("../data/exp/final_sine_noff.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["t","pos_deg","ref_deg","iq"]); w.writerows(rows0)
with open("../data/exp/final_sine_ff.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["t","pos_deg","ref_deg","iq"]); w.writerows(rows1)

ax.requested_state = AXIS_STATE_IDLE
json.dump({"pg":PG,"vg":VG,"vi":VI,"gw":GW,"gs":True,"rms_no_ff":r0,"rms_ff":r1},
          open("../data/exp/final_cfg.json","w"), indent=1)
print("done")
