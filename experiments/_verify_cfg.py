import sys, time, json
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import odrive
from odrive.enums import *
time.sleep(3)
d = odrive.find_any(timeout=20)
ax = d.axis0
print('FW %d.%d.%d  Vbus %.2f V  state %d' % (d.fw_version_major,d.fw_version_minor,d.fw_version_revision,d.vbus_voltage,ax.current_state))
print('Kt=%.6f  Ilim=%.1f  vel_limit=%.0f  pos_gain=%.1f  vel_gain=%.5f  vel_int=%.4f' % (
  ax.motor.config.torque_constant, ax.motor.config.current_lim, ax.controller.config.vel_limit,
  ax.controller.config.pos_gain, ax.controller.config.vel_gain, ax.controller.config.vel_integrator_gain))
print('R=%.4f  L=%.2f uH  OV=%.1f  UV=%.1f' % (ax.motor.config.phase_resistance, ax.motor.config.phase_inductance*1e6, d.config.dc_bus_overvoltage_trip_level, d.config.dc_bus_undervoltage_trip_level))
print('errors axis=%d motor=%d enc=%d ctrl=%d' % (ax.error, ax.motor.error, ax.encoder.error, ax.controller.error))
print('pos=%.5f turn  (%.2f deg)' % (ax.encoder.pos_estimate, ax.encoder.pos_estimate*360))