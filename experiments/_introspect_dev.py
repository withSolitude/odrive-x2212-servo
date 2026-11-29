import sys, odrive
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
d = odrive.find_any(timeout=10)
print('type:', type(d).__name__)
names = [a for a in dir(d) if not a.startswith('_')]
print('top attrs:', names[:40])
print('version-ish:', [a for a in names if 'version' in a.lower()])
for a in ('fw_version_major','fw_version_minor','fw_version_revision','hw_version_major','hw_version_minor','hw_version_variant','vbus_voltage','serial_number'):
    try: print(' ', a, '=', getattr(d, a))
    except Exception as e: print(' ', a, '->', type(e).__name__)
ax = d.axis0
print('axis attrs:', [a for a in dir(ax) if not a.startswith('_')][:30])
print('state:', ax.current_state, 'error:', ax.error)
print('pole_pairs:', ax.motor.config.pole_pairs, 'cpr:', ax.encoder.config.cpr)
print('pos:', ax.encoder.pos_estimate, 'vel:', ax.encoder.vel_estimate, 'ready:', ax.encoder.is_ready)
print('R:', ax.motor.config.phase_resistance, 'L:', ax.motor.config.phase_inductance)