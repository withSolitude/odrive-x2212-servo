import sys, time, math, csv, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv=0.0):
    try: return getattr(o,n)
    except Exception: return dv

KT = 0.008438
def setup(ax, ilim=4.0):
    ax.motor.config.torque_constant = KT
    ax.motor.config.current_lim = ilim
    ax.motor.config.current_lim_margin = ilim + 2
    ax.controller.config.pos_gain = 20.0
    ax.controller.config.vel_gain = 0.010
    ax.controller.config.vel_integrator_gain = 0.10
    ax.controller.config.vel_limit = 20.0
    ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
    ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
    ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0

d = odrive.find_any(timeout=15); ax = d.axis0
setup(ax)
ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL; time.sleep(0.4)

# ---- 1) 30 r/min 正反转扫描各 2 圈 ----
V = 0.5   # turn/s = 30 rpm
data = {}
for tag, sgn in (("fwd", 1), ("bwd", -1)):
    p0 = ax.encoder.pos_estimate
    ax.controller.input_pos = p0; time.sleep(0.3)
    t0 = time.time(); rows=[]
    while time.time()-t0 < 4.0:
        t = time.time()-t0
        ax.controller.input_pos = p0 + sgn*V*t
        rows.append((ax.encoder.pos_estimate*360.0, ax.motor.current_control.Iq_measured))
        time.sleep(0.002)
    data[tag] = rows
    ax.controller.input_pos = p0
    time.sleep(0.3)
print("sweep done: fwd %d bwd %d samples" % (len(data['fwd']), len(data['bwd'])))

# ---- 2) 分箱平均 ----
NB = 360
def binavg(rows):
    acc = [0.0]*NB; cnt = [0]*NB
    for pos, iq in rows:
        b = int(pos % 360.0)
        acc[b] += iq; cnt[b] += 1
    out = [acc[i]/cnt[i] if cnt[i] else None for i in range(NB)]
    # 补空
    for i in range(NB):
        if out[i] is None:
            for dlt in range(1, NB):
                j = (i+dlt) % NB
                if out[j] is not None: out[i] = out[j]; break
    return out
f = binavg(data['fwd']); b = binavg(data['bwd'])
cog = [(f[i]+b[i])/2.0 for i in range(NB)]      # 齿槽分量
frc = [(f[i]-b[i])/2.0 for i in range(NB)]      # 摩擦分量
peak = max(abs(x) for x in cog)
print("cogging: peak %.3f A = %.4f Nm (%.1f%% rated)   friction mean %.3f A = %.4f Nm" % (
    peak, peak*KT, 100*peak*KT/(KT*15), sum(frc)/NB, sum(frc)/NB*KT))
with open("../data/exp/cog_lut_exp.csv","w",newline="") as fp:
    w=csv.writer(fp); w.writerow(["deg","iq_cog","iq_fric"])
    for i in range(NB): w.writerow([i, cog[i], frc[i]])

# ---- 3) 10 r/min 补偿前后 ----
def run_low(use_ff, dur=6.0):
    p0 = ax.encoder.pos_estimate
    ax.controller.input_pos = p0; time.sleep(0.4)
    v = 10.0/60.0
    t0 = time.time(); vel=[]
    while time.time()-t0 < dur:
        t = time.time()-t0
        pos_ref = p0 + v*t
        ax.controller.input_pos = pos_ref
        if use_ff:
            deg = (ax.encoder.pos_estimate*360.0) % 360.0
            i_ff = cog[int(deg)] if use_ff else 0.0
            ax.controller.input_torque = i_ff * KT
        time.sleep(0.002)
        if t > 1.5: vel.append(ax.encoder.vel_estimate)
    ax.controller.input_torque = 0.0
    ax.controller.input_pos = p0; time.sleep(0.4)
    pp = (max(vel)-min(vel))/v*100
    rms = math.sqrt(sum((x-v)**2 for x in vel)/len(vel))/v*100
    return pp, rms, sum(vel)/len(vel)*60

pp0, rms0, n0 = run_low(False)
pp1, rms1, n1 = run_low(True)
print("10 r/min 无前馈: 平均 %.1f rpm  pp %.0f%%  rms %.0f%%" % (n0, pp0, rms0))
print("10 r/min 有前馈: 平均 %.1f rpm  pp %.0f%%  rms %.0f%%" % (n1, pp1, rms1))
ax.requested_state = AXIS_STATE_IDLE
print("done err=%d" % ax.error)
