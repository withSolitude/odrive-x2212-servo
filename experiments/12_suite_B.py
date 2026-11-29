import sys, time, math, csv, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv=0.0):
    try: return getattr(o,n)
    except Exception: return dv

KT = 0.008438
def cfg_common(ax, ilim):
    ax.motor.config.torque_constant = KT
    ax.motor.config.current_lim = ilim
    ax.motor.config.current_lim_margin = ilim + 2
    ax.controller.config.pos_gain = 20.0
    ax.controller.config.vel_gain = 0.010
    ax.controller.config.vel_integrator_gain = 0.10
    ax.controller.config.vel_limit = 30.0
    ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
    ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0

def enter(ax):
    ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
    time.sleep(0.4)
    return ax.current_state == AXIS_STATE_CLOSED_LOOP_CONTROL


def prep(ax):
    """每次上电后必做：清错 + 编码器偏置标定（约 9 s，电机会转一圈）"""
    ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0
    if ax.encoder.is_ready:
        return True
    ax.motor.config.current_lim = 2.0
    ax.motor.config.calibration_current = 1.5
    try: ax.config.calibration_lockin.current = 1.5
    except Exception: pass
    print("  编码器偏置标定中（电机会转一圈）...")
    ax.requested_state = AXIS_STATE_ENCODER_OFFSET_CALIBRATION
    t0 = time.time()
    while time.time()-t0 < 20:
        if ax.current_state == AXIS_STATE_IDLE and time.time()-t0 > 0.5:
            break
        time.sleep(0.05)
    print("  is_ready=%s enc_err=%d" % (ax.encoder.is_ready, ax.encoder.error))
    return ax.encoder.is_ready

d = odrive.find_any(timeout=15); ax = d.axis0
if not prep(ax):
    print('偏置标定失败'); sys.exit(1)
os.makedirs("../data/exp", exist_ok=True)
lut = []
with open("../data/exp/cog_lut_exp.csv") as f:
    r = csv.reader(f); next(r)
    for row in r: lut.append(float(row[1]))
print("LUT loaded, peak %.3f A" % max(abs(x) for x in lut))

# ============ B1: 90deg step, 8A ============
cfg_common(ax, 8.0)
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
if not enter(ax):
    print("闭环失败 err=%d" % ax.error); sys.exit(1)
p0 = ax.encoder.pos_estimate
ax.controller.input_pos = p0; time.sleep(0.4)
t0 = time.time(); rows=[]
while time.time()-t0 < 1.6:
    t = time.time()-t0
    ax.controller.input_pos = p0 + (90.0/360.0 if t > 0.05 else 0.0)
    rows.append((t, ax.encoder.pos_estimate*360, ax.encoder.vel_estimate, ax.motor.current_control.Iq_measured))
    time.sleep(0.002)
start, target = p0*360, p0*360+90.0
pos=[r[1] for r in rows]; tt=[r[0] for r in rows]
peak=max(pos)
def first(pred):
    for i,p in enumerate(pos):
        if pred(p): return tt[i]
    return float('nan')
print("[B1] 90deg: 超调 %.1f%%  上升 %.0f ms  Ipk %.2f A  Vpk %.2f turn/s  终值 %.2f deg" % (
    (peak-target)/90*100, (first(lambda p:p>=start+81)-first(lambda p:p>=start+9))*1000,
    max(abs(r[3]) for r in rows), max(abs(r[2]) for r in rows), pos[-1]))
with open("../data/exp/B1_step90.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["t","pos_deg","vel","iq"]); w.writerows(rows)
ax.requested_state = AXIS_STATE_IDLE; time.sleep(0.3)

# ============ B2: 速度模式低速 ============
cfg_common(ax, 4.0)
ax.controller.config.control_mode = CONTROL_MODE_VELOCITY_CONTROL
if not enter(ax):
    print("速度模式闭环失败 err=%d" % ax.error); sys.exit(1)

def vel_run(rpm, use_ff, dur=7.0):
    v = rpm/60.0
    ax.controller.input_vel = 0.0
    ax.controller.input_torque = 0.0
    time.sleep(0.5)
    ax.controller.input_vel = v
    t0=time.time(); vel=[]; rows=[]
    while time.time()-t0 < dur:
        if use_ff:
            deg = (ax.encoder.pos_estimate*360.0) % 360.0
            ax.controller.input_torque = lut[int(deg)] * KT
        t = time.time()-t0
        rows.append((t, ax.encoder.vel_estimate, ax.motor.current_control.Iq_measured,
                     ax.encoder.pos_estimate*360))
        if t > 2.0: vel.append(ax.encoder.vel_estimate)
        time.sleep(0.002)
    ax.controller.input_torque = 0.0
    ax.controller.input_vel = 0.0
    time.sleep(0.3)
    pp = (max(vel)-min(vel))/v*100 if vel else float('nan')
    rms = math.sqrt(sum((x-v)**2 for x in vel)/len(vel))/v*100 if vel else float('nan')
    return pp, rms, (sum(vel)/len(vel))*60, rows

for rpm in (10, 30, 60):
    pp, rms, n, rows = vel_run(rpm, False)
    print("[B2] %2d r/min 无前馈: 平均 %5.1f  pp %6.0f%%  rms %5.0f%%" % (rpm, n, pp, rms))
    if rpm == 10:
        with open("../data/exp/B2_vel10.csv","w",newline="") as f:
            w=csv.writer(f); w.writerow(["t","vel","iq","pos_deg"]); w.writerows(rows)

for rpm in (10, 30):
    pp, rms, n, rows = vel_run(rpm, True)
    print("[B3] %2d r/min 有前馈: 平均 %5.1f  pp %6.0f%%  rms %5.0f%%" % (rpm, n, pp, rms))
    if rpm == 10:
        with open("../data/exp/B3_vel10_ff.csv","w",newline="") as f:
            w=csv.writer(f); w.writerow(["t","vel","iq","pos_deg"]); w.writerows(rows)

ax.requested_state = AXIS_STATE_IDLE
print("done err=%d" % ax.error)
