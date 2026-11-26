"""07_cogging.py — 锁转子逐点静态标定，生成 cog_lut_exp.npy（672 点）。

原理：转子被机械锁定后，逐步增大 i_q 直到位置反馈出现“即将转动”的阈值，
记录该位置的临界电流。该方法不受环路带宽与惯性影响，是 ODrive anticogging 的思路。
"""
import odrive, time, numpy as np
from odrive.enums import *

N = 672
odrv = odrive.find_any(); ax = odrv.axis0
ax.controller.config.control_mode = CONTROL_MODE_TORQUE_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
ax.motor.config.current_lim = 5.0        # 标定务必限流
ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL

def lock_at(angle_turn):
    ax.controller.input_pos = angle_turn      # 位置模式先把转子带到目标角
    time.sleep(0.3)

lut = np.zeros(N)
for k in range(N):
    th = 360.0 * k / N
    lock_at(k / N)
    i, step = 0.0, 0.05
    while i < 3.0:
        ax.controller.input_torque = i * 0.008438
        time.sleep(0.05)
        if abs(ax.encoder.vel_estimate) > 0.5:   # 动了 → 临界
            break
        i += step
    lut[k] = i
    ax.controller.input_torque = 0.0
    if k % 50 == 0:
        print("%4d/%d  theta=%.1f deg  i=%.3f A  T=%.1f C" %
              (k, N, th, i, ax.motor.fet_thermistor.temperature))

np.save("../data/exp/cog_lut_exp.npy", lut)
print("saved, peak = %.3f A (%.4f Nm)" % (lut.max(), lut.max() * 0.008438))
