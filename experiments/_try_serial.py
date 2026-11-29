import sys, threading, os, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
def bail():
    time.sleep(9); print('WATCHDOG: serial path hung'); os._exit(2)
threading.Thread(target=bail, daemon=True).start()
try:
    import serial
    s = serial.Serial('COM7', 115200, timeout=0.5)
    print('COM7 opened ok, is_open=', s.is_open)
    s.close()
except Exception as e:
    print('COM7 open failed:', type(e).__name__, str(e)[:120])
    os._exit(3)
import fibre
try:
    d = fibre.find_any('serial:COM7', timeout=5)
    print('FIBRE OVER SERIAL OK ->', d)
except Exception as e:
    print('fibre serial FAIL:', type(e).__name__, str(e)[:160])