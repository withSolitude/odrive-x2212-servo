import sys, odrive
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
d = odrive.find_any(timeout=10)
ax = d.axis0
print('FW %d.%d.%d  HW %d.%d-%d  Vbus %.2f V' % (d.fw_version_major,d.fw_version_minor,d.fw_version_revision,d.hw_version_major,d.hw_version_minor,d.hw_version_variant,d.vbus_voltage))
print('state', ax.current_state, 'axis.err', ax.error, 'motor.err', ax.motor.error, 'enc.err', ax.encoder.error, 'ctrl.err', ax.controller.error)
c = ax.controller.config
for a in ('control_mode','input_mode','pos_gain','vel_gain','vel_integrator_gain','vel_limit','enable_vel_limit','enable_gain_scheduling'):
    print('  ctrl.%-22s' % a, getattr(c, a, 'N/A'))
m = ax.motor.config
for a in ('motor_type','current_lim','current_lim_margin','calibration_current','requested_current_range','current_control_bandwidth','torque_constant','pole_pairs'):
    print('  motor.%-21s' % a, getattr(m, a, 'N/A'))
e = ax.encoder.config
for a in ('cpr','bandwidth','use_index','mode','abs_spi_cs_gpio_pin'):
    print('  enc.%-23s' % a, getattr(e, a, 'N/A'))
print('  dc OV trip', d.config.dc_bus_overvoltage_trip_level, ' UV trip', d.config.dc_bus_undervoltage_trip_level)
print('  brake_resistor', getattr(d.config,'brake_resistor0',None) and d.config.brake_resistor0.enable)
print('  pos_estimate %.5f  pos_abs?  vel %.4f  Iq %.3f' % (ax.encoder.pos_estimate, ax.encoder.vel_estimate, ax.motor.current_control.Iq_measured))