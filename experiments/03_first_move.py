"""03_first_move.py — 首次闭环：保持 -> +2deg -> 回位，全程看门狗"""
import sys, time, json, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *

d = odrive.find_any(timeout=15)
ax = d.axis0
rows = []
VMAX = 5.0     # turn/s
IMAX = 2.6

def sample(t0):
    rows.append((time.time() - t0,
                 ax.controller.input_pos * 360.0,
                 ax.encoder.pos_estimate * 360.0,
                 ax.encoder.vel_estimate,
                 ax.motor.current_control.Iq_measured))

def guard(phase):
    v = abs(ax.encoder.vel_estimate); i = abs(ax.motor.current_control.Iq_measured)
    bad = (v > VMAX) or (i > IMAX) or (ax.error != 0)
    if bad:
        ax.requested_state = AXIS_STATE_IDLE
        print("!! 看门狗动作 phase=%s v=%.2f i=%.2f err=%d -> IDLE" % (phase, v, i, ax.error))
        return True
    return False

ax.controller.config.vel_limit = 5.0
ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
time.sleep(0.5)
if ax.error != 0:
    print("闭环失败 err=%d" % ax.error); sys.exit(1)

p0 = ax.encoder.pos_estimate
ax.controller.input_pos = p0
print("保持位置 %.2f deg" % (p0 * 360))
t0 = time.time()
while time.time() - t0 < 0.4:
    sample(t0); time.sleep(0.005)
    if guard("hold"): sys.exit(2)

target = p0 + 2.0 / 360.0
ax.controller.input_pos = target
t1 = time.time()
while time.time() - t1 < 0.8:
    sample(t0); time.sleep(0.005)
    if guard("move"): sys.exit(3)

p1 = ax.encoder.pos_estimate
ax.controller.input_pos = p0
t2 = time.time()
while time.time() - t2 < 0.8:
    sample(t0); time.sleep(0.005)
    if guard("back"): sys.exit(4)

ax.requested_state = AXIS_STATE_IDLE
p2 = ax.encoder.pos_estimate
print("移动后 %.3f deg (目标 %.3f)" % (p1 * 360, target * 360))
print("回位后 %.3f deg (目标 %.3f)" % (p2 * 360, p0 * 360))
print("最大速度 %.2f turn/s   最大电流 %.2f A" % (max(abs(r[3]) for r in rows), max(abs(r[4]) for r in rows)))

os.makedirs("../data/exp", exist_ok=True)
with open("../data/exp/03_first_move.csv", "w", newline="") as f:
    import csv
    w = csv.writer(f); w.writerow(["t", "pos_ref_deg", "pos_deg", "vel_turns", "iq"]); w.writerows(rows)
print("samples", len(rows))
