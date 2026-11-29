"""00_check.py — 上电自检：找设备、读固件/母线/错误/编码器状态。
用法：python 00_check.py
"""
import sys, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import usb.core
import odrive
from odrive.enums import *

def main():
    print("== USB 扫描 ==")
    for vid, name in ((0x1209, "ODrive (pid.codes)"), (0x0483, "STM32 DFU")):
        try:
            devs = list(usb.core.find(find_all=True, idVendor=vid) or [])
        except Exception as e:
            print("  usb error:", e); devs = []
        for d in devs:
            print("  VID:%04X PID:%04X  %s" % (d.idVendor, d.idProduct, name))

    print("== 连接 ==")
    try:
        odrv = odrive.find_any(timeout=8)
    except Exception:
        odrv = None
    if odrv is None:
        print("未找到 ODrive：检查供电、USB 线、WinUSB 驱动(Zadig)")
        return 1
    print("  固件:", odrv.fw_version)
    print("  母线电压: %.2f V" % odrv.vbus_voltage)
    ax = odrv.axis0
    print("  状态机: %s" % ax.current_state)
    print("  电机错误: %s   编码器错误: %s   控制器错误: %s"
          % (ax.motor.error, ax.encoder.error, ax.controller.error))
    print("  R = %.4f ohm   L = %.6f H   pole_pairs = %d"
          % (ax.motor.config.phase_resistance, ax.motor.config.phase_inductance,
             ax.motor.config.pole_pairs))
    print("  encoder cpr = %d, ready = %s" % (ax.encoder.config.cpr, ax.encoder.is_ready))
    print("  pos = %.4f turn, vel = %.4f turn/s"
          % (ax.encoder.pos_estimate, ax.encoder.vel_estimate))
    print("  current_lim = %.1f A, vel_limit = %.1f turn/s"
          % (ax.motor.config.current_lim, ax.controller.config.vel_limit))
    return 0

if __name__ == "__main__":
    sys.exit(main())
