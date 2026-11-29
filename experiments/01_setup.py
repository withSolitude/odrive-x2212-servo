"""01_setup.py — 参数写入 + 全标定（ODrive v3.6-56V / X2212 980KV / 24V 10A）

注意：ODrive 的增益单位是「圈」和「Nm」：
  pos_gain            [1/s]             = 37.7      （rad 制数值相同）
  vel_gain            [Nm/(rad/s)]      = 0.00314   （不是 A/(rad/s)！）
  vel_integrator_gain [Nm/(rad/s^2)]    = 0.0987
  vel_limit           [turn/s]          = 90        （≈5400 r/min）
"""
import odrive, time, json, os, sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from odrive.enums import *

def setp(o, name, val, tag=""):
    """容错写参数：固件版本不同就跳过，不中断标定"""
    try:
        setattr(o, name, val); return True
    except Exception as e:
        print("  [skip] %s%s: %s" % (tag, name, str(e)[:60])); return False

odrv = odrive.find_any(timeout=20)
ax = odrv.axis0
print("固件 %s   母线 %.2f V" % (odrv.fw_version, odrv.vbus_voltage))

# ---- 按实测母线自动适配保护阈值（12 V 台架 / 24 V 台架通用）----
VB = odrv.vbus_voltage
SUPPLY_A = 3.0                                     # 台架电源限流，改这里
setp(odrv.config, "dc_bus_overvoltage_trip_level", round(VB * 1.35 + 1, 1))
setp(odrv.config, "dc_bus_undervoltage_trip_level", round(VB * 0.65, 1))
CUR = min(15.0, SUPPLY_A * 0.8)
print("保护: UV %.1f V / OV %.1f V ; 限流 %.1f A" % (VB * 0.65, VB * 1.35 + 1, CUR))

# ---- 制动电阻（未安装）----
setp(odrv.config, "brake_resistor0.enable", False, "odrv.config.")

# ---- 电机 ----
setp(ax.motor.config, "pole_pairs", 7, "motor.")
setp(ax.motor.config, "torque_constant", 0.008438, "motor.")
setp(ax.motor.config, "current_lim", CUR, "motor.")
setp(ax.motor.config, "current_lim_margin", round(CUR, 1), "motor.")
setp(ax.motor.config, "calibration_current", min(5.0, SUPPLY_A * 0.6), "motor.")
setp(ax.motor.config, "requested_current_range", 20.0, "motor.")
setp(ax.motor.config, "resistance_calib_max_voltage", 4.0, "motor.")
setp(ax.motor.config, "current_control_bandwidth", 1000.0, "motor.")

# ---- 编码器 ----
setp(ax.encoder.config, "cpr", 8192, "encoder.")
setp(ax.encoder.config, "bandwidth", 1000.0, "encoder.")
setp(ax.encoder.config, "use_index", False, "encoder.")

# ---- 控制器 ----
setp(ax.controller.config, "pos_gain", 37.7, "controller.")
setp(ax.controller.config, "vel_gain", 0.00314, "controller.")
setp(ax.controller.config, "vel_integrator_gain", 0.0987, "controller.")
setp(ax.controller.config, "vel_limit", 90.0, "controller.")
setp(ax.controller.config, "control_mode", CONTROL_MODE_POSITION_CONTROL, "controller.")
setp(ax.controller.config, "input_mode", INPUT_MODE_PASSTHROUGH, "controller.")
setp(ax.controller.config, "enable_vel_limit", True, "controller.")

print(">>> 开始全标定，电机会自己转，请手离开联轴器")
ax.requested_state = AXIS_STATE_FULL_CALIBRATION_SEQUENCE
t0 = time.time()
while ax.current_state != AXIS_STATE_IDLE and time.time() - t0 < 90:
    time.sleep(0.2)

print("电机错误: %s   编码器错误: %s" % (ax.motor.error, ax.encoder.error))
print("R = %.4f ohm" % ax.motor.config.phase_resistance)
print("L = %.6f H  (%.1f uH)" % (ax.motor.config.phase_inductance,
                                ax.motor.config.phase_inductance * 1e6))
print("encoder ready: %s   cpr=%d" % (ax.encoder.is_ready, ax.encoder.config.cpr))

os.makedirs("../data/exp", exist_ok=True)
json.dump({"fw": odrv.fw_version, "vbus": odrv.vbus_voltage,
           "R": ax.motor.config.phase_resistance,
           "L": ax.motor.config.phase_inductance,
           "pole_pairs": ax.motor.config.pole_pairs,
           "cpr": ax.encoder.config.cpr},
          open("../data/exp/motor_calib.json", "w"), indent=2)
odrv.save_configuration()
print(">>> 标定完成，R/L 已写入 data/exp/motor_calib.json")
