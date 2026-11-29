"""02_apply_config.py — 按 12V/3A 台架安全改参数，并重标 R/L（不转动电机）"""
import sys, time, json, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
from odrive.enums import *

d = odrive.find_any(timeout=10)
ax = d.axis0
KT = 0.008438

def chk(tag):
    print("  [%s] axis=%d motor=%d enc=%d ctrl=%d" %
          (tag, ax.error, ax.motor.error, ax.encoder.error, ax.controller.error))

print("1) 进入 IDLE（释放电机）")
ax.requested_state = AXIS_STATE_IDLE
time.sleep(0.5)
chk("idle")

print("2) 写入安全参数")
ax.motor.config.torque_constant = KT
ax.motor.config.current_lim = 2.4
ax.motor.config.current_lim_margin = 2.4
ax.motor.config.calibration_current = 1.8
ax.motor.config.resistance_calib_max_voltage = 2.0
ax.motor.config.requested_current_range = 10.0
ax.motor.config.current_control_bandwidth = 1000.0

ax.controller.config.pos_gain = 37.7
ax.controller.config.vel_gain = 0.00314
ax.controller.config.vel_integrator_gain = 0.0987
ax.controller.config.vel_limit = 60.0
ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
ax.controller.config.enable_vel_limit = True

d.config.dc_bus_overvoltage_trip_level = 15.0
d.config.dc_bus_undervoltage_trip_level = 9.0
print("   Kt=%.6f  Ilim=%.1fA  vel_limit=%.0f turn/s  OV=15V UV=9V" %
      (ax.motor.config.torque_constant, ax.motor.config.current_lim,
       ax.controller.config.vel_limit))
chk("cfg")

print("3) 只做电机标定（测 R/L，不转）")
ax.requested_state = AXIS_STATE_MOTOR_CALIBRATION
t0 = time.time()
while ax.current_state != AXIS_STATE_IDLE and time.time() - t0 < 30:
    time.sleep(0.2)
chk("motcal")
R = ax.motor.config.phase_resistance
L = ax.motor.config.phase_inductance
print("   R = %.4f ohm   L = %.2f uH" % (R, L * 1e6))

os.makedirs("../data/exp", exist_ok=True)
json.dump({"fw": "%d.%d.%d" % (d.fw_version_major, d.fw_version_minor, d.fw_version_revision),
           "hw": "%d.%d-%d" % (d.hw_version_major, d.hw_version_minor, d.hw_version_variant),
           "vbus": d.vbus_voltage, "R": R, "L": L, "cpr": ax.encoder.config.cpr,
           "pole_pairs": ax.motor.config.pole_pairs, "Kt": KT},
          open("../data/exp/motor_calib.json", "w"), indent=2)
print("4) 保存配置")
d.save_configuration()
print("DONE")
