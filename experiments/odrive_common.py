"""odrive_common.py — 统一的连接与运行时配置（不写 Flash，避免重启回退）"""
import time
import odrive
from odrive.enums import *

KT = 0.008438
POS_GAIN = 37.7
VEL_GAIN = 0.0197          # Nm/(turn/s) = J*wv*2pi
VEL_INT = 0.62             # Nm/(turn/s^2)
CUR_LIM = 2.4

def connect(timeout=15):
    d = odrive.find_any(timeout=timeout)
    return d, d.axis0

def apply(ax, cur_lim=CUR_LIM, vel_limit=60.0, ov=15.0, uv=9.0):
    """运行时写参数；不调用 save_configuration"""
    ax.motor.config.torque_constant = KT
    ax.motor.config.current_lim = cur_lim
    ax.motor.config.current_lim_margin = cur_lim
    ax.controller.config.pos_gain = POS_GAIN
    ax.controller.config.vel_gain = VEL_GAIN
    ax.controller.config.vel_integrator_gain = VEL_INT
    ax.controller.config.vel_limit = vel_limit
    ax.controller.config.control_mode = CONTROL_MODE_POSITION_CONTROL
    ax.controller.config.input_mode = INPUT_MODE_PASSTHROUGH
    try:
        d = ax._parent
    except Exception:
        pass
    return ax

def close_loop(ax, timeout=1.0):
    ax.requested_state = AXIS_STATE_CLOSED_LOOP_CONTROL
    t0 = time.time()
    while time.time() - t0 < timeout:
        if ax.current_state == AXIS_STATE_CLOSED_LOOP_CONTROL:
            return True
        time.sleep(0.02)
    return ax.current_state == AXIS_STATE_CLOSED_LOOP_CONTROL

def idle(ax):
    ax.requested_state = AXIS_STATE_IDLE
