import sys, time, csv
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *

def run(ax, vg, vi, pg, deg=10.0):
    ax.controller.config.vel_gain = vg
    ax.controller.config.vel_integrator_gain = vi
    ax.controller.config.pos_gain = pg
    ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
    time.sleep(0.4)
    if ax.current_state != AXIS_STATE_CLOSED_LOOP_CONTROL:
        return None
    p0 = ax.encoder.pos_estimate
    ax.controller.input_pos = p0
    time.sleep(0.35)
    rows=[]; t0=time.time()
    ax.controller.input_pos = p0 + deg/360.0
    while time.time()-t0 < 1.0:
        rows.append((time.time()-t0, ax.encoder.pos_estimate*360, ax.encoder.vel_estimate,
                     ax.motor.current_control.Iq_measured))
        if abs(ax.motor.current_control.Iq_measured) > 3.5 or abs(ax.encoder.vel_estimate) > 8:
            break
        time.sleep(0.002)
    ax.requested_state = AXIS_STATE_IDLE
    time.sleep(0.2)
    start=p0*360; target=start+deg
    pos=[r[1] for r in rows]; tt=[r[0] for r in rows]
    peak=max(pos)
    os=(peak-target)/deg*100
    def first(pred):
        for i,p in enumerate(pos):
            if pred(p): return tt[i]
        return float('nan')
    tr=(first(lambda p: p>=start+0.9*deg)-first(lambda p: p>=start+0.1*deg))*1000
    return dict(os=os, tr=tr, ipk=max(abs(r[3]) for r in rows), vpk=max(abs(r[2]) for r in rows), rows=rows)

d = odrive.find_any(timeout=15); ax = d.axis0
ax.motor.config.torque_constant = 0.008438
ax.motor.config.current_lim = 2.0
ax.controller.config.vel_limit = 20.0
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
for name, vg, vi, pg in [("软(当前)",0.010,0.10,20.0), ("中",0.016,0.30,28.0), ("设计值",0.020,0.62,37.7)]:
    ax.error=0; ax.motor.error=0; ax.encoder.error=0; ax.controller.error=0
    r = run(ax, vg, vi, pg)
    if r is None:
        print("%-8s 闭环失败 err=%d" % (name, ax.error)); continue
    print("%-8s vel=%.3f veli=%.2f pos=%.1f | 超调 %5.1f%%  tr %4.0f ms  Ipk %.2f A  Vpk %.2f" % (
        name, vg, vi, pg, r['os'], r['tr'], r['ipk'], r['vpk']))
