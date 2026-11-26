"""03_step.py — 90 度位置阶跃，200 Hz 采样，输出 CSV。"""
import odrive, time, csv, os
from odrive.enums import *

odrv = odrive.find_any()
ax = odrv.axis0
ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
ax.controller.input_pos = 0.0
time.sleep(0.5)

rows, t0 = [], time.time()
ax.controller.input_pos = 0.25          # 90 deg = 0.25 turn
while time.time() - t0 < 0.6:
    rows.append((time.time() - t0,
                 ax.controller.input_pos * 360.0,
                 ax.encoder.pos_estimate * 360.0,
                 ax.encoder.vel_estimate,
                 ax.motor.current_control.Iq_measured,
                 ax.motor.current_control.Id_measured))
    time.sleep(0.005)

os.makedirs("../data/exp", exist_ok=True)
with open("../data/exp/step.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["t", "pos_ref", "pos", "vel", "iq", "id"]); w.writerows(rows)
print("saved %d samples" % len(rows))
