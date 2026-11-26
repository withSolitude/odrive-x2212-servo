"""01_setup.py — 写入参数并执行完整标定。固件 0.5.x 语法。"""
import odrive, time, json, os
from odrive.enums import *

odrv = odrive.find_any(timeout=20)
ax = odrv.axis0
print("ODrive", odrv.fw_version, "Vbus=%.2f V" % odrv.vbus_voltage)

ax.motor.config.pole_pairs = 7
ax.motor.config.torque_constant = 0.008438
ax.motor.config.current_lim = 15
ax.motor.config.calibration_current = 10
ax.motor.config.resistance_calib_max_voltage = 4
ax.encoder.config.cpr = 8192
ax.encoder.config.bandwidth = 1000
ax.controller.config.pos_gain = 37.7
ax.controller.config.vel_gain = 0.372
ax.controller.config.vel_integrator_gain = 11.7
ax.controller.config.vel_limit = 550
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH

ax.requested_state = AXIS_STATE_FULL_CALIBRATION_SEQUENCE
while ax.current_state != AXIS_STATE_IDLE:
    time.sleep(0.2)

print("R = %.4f ohm   L = %.6f H" % (ax.motor.config.phase_resistance,
                                     ax.motor.config.phase_inductance))
print("encoder ready:", ax.encoder.is_ready)
os.makedirs("../data/exp", exist_ok=True)
json.dump({"R": ax.motor.config.phase_resistance,
           "L": ax.motor.config.phase_inductance},
          open("../data/exp/motor_calib.json", "w"), indent=2)
odrv.save_configuration()
print(">>> 若 R/L 与 0.133 ohm / 45 uH 偏差 >15%，回填 params_x2212.m 后重新仿真")
