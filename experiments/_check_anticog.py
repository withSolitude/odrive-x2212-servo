import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import odrive
d = odrive.find_any(timeout=15); ax = d.axis0
c = ax.controller
names = [a for a in dir(c) if not a.startswith('_')]
print("controller attrs:", names)
cfg = c.config
print("config attrs:", [a for a in dir(cfg) if not a.startswith('_')])
if hasattr(cfg, 'anticogging'):
    ac = cfg.anticogging
    print("anticogging attrs:", [a for a in dir(ac) if not a.startswith('_')])
    for f in ('anticogging_enabled','pre_calibrated','calib_anticogging','calib_pos_threshold','calib_vel_threshold','index'):
        print("  ", f, "=", getattr(ac, f, "NA"))
else:
    print("no anticogging on this firmware")
