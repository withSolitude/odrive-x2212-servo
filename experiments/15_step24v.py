import sys, time, csv, math
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *
def g(o,n,dv=0.0):
    try: return getattr(o,n)
    except Exception: return dv

time.sleep(6)
d = odrive.find_any(timeout=20); ax = d.axis0
print("vbus=%.2f state=%d err axis=%d motor=%d" % (d.vbus_voltage, ax.current_state, ax.error, ax.motor.error))

ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0
if not ax.encoder.is_ready:
    ax.motor.config.current_lim = 3.0
    ax.motor.config.calibration_current = 2.0
    try: ax.config.calibration_lockin.current = 2.0
    except Exception: pass
    print("编码器偏置标定中（电机转一圈）...")
    ax.requested_state = AXIS_STATE_ENCODER_OFFSET_CALIBRATION
    t0=time.time()
    while time.time()-t0 < 25:
        if ax.current_state == AXIS_STATE_IDLE and time.time()-t0 > 0.5: break
        time.sleep(0.05)
    print("  is_ready=%s enc_err=%d" % (ax.encoder.is_ready, ax.encoder.error))
if not ax.encoder.is_ready:
    print("标定失败，停止"); sys.exit(1)

ax.motor.config.torque_constant = 0.008438
ax.motor.config.current_lim = 6.0
ax.motor.config.current_lim_margin = 8.0
ax.controller.config.pos_gain = 20.0
ax.controller.config.vel_gain = 0.010
ax.controller.config.vel_integrator_gain = 0.10
ax.controller.config.vel_limit = 90.0
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
time.sleep(0.5)
print("closed loop: state=%d err=%d" % (ax.current_state, ax.error))
if ax.current_state != AXIS_STATE_CLOSED_LOOP_CONTROL: sys.exit(1)

p0 = ax.encoder.pos_estimate
ax.controller.input_pos = p0; time.sleep(0.4)
t0=time.time(); rows=[]
while time.time()-t0 < 1.5:
    t = time.time()-t0
    ax.controller.input_pos = p0 + (90.0/360.0 if t > 0.05 else 0.0)
    rows.append((t, ax.encoder.pos_estimate*360, ax.encoder.vel_estimate, ax.motor.current_control.Iq_measured))
    if abs(ax.motor.current_control.Iq_measured) > 8:
        print("!! overcurrent"); break
    time.sleep(0.002)
ax.requested_state = AXIS_STATE_IDLE

start=p0*360; target=start+90.0
pos=[r[1] for r in rows]; tt=[r[0] for r in rows]
def first(pred):
    for i,p in enumerate(pos):
        if pred(p): return tt[i]
    return float('nan')
tr=(first(lambda p:p>=start+81)-first(lambda p:p>=start+9))*1000
print("[24V] 90deg: 超调 %.1f%%  上升 %.0f ms  Ipk %.2f A  Vpk %.2f turn/s  终值误差 %.2f deg" % (
    (max(pos)-target)/90*100, tr, max(abs(r[3]) for r in rows), max(abs(r[2]) for r in rows), pos[-1]-target))
with open("../data/exp/C1_step90_24v.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["t","pos_deg","vel","iq"]); w.writerows(rows)
print("vbus during = %.2f" % d.vbus_voltage)
