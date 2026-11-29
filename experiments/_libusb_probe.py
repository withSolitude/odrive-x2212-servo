import sys, usb.core, usb.util
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
d = usb.core.find(idVendor=0x1209, idProduct=0x0D32)
print('device object:', d)
print('backend:', d.backend)
for fn in ('open','set_configuration'):
    try:
        getattr(d, fn)(); print(fn, 'OK')
    except Exception as e:
        print(fn, 'FAIL', type(e).__name__, str(e)[:120])
try:
    print('active config:', d.bConfigurationValue)
except Exception as e:
    print('cfg err', str(e)[:120])
try:
    usb.util.claim_interface(d, 2); print('claim 2 OK')
    usb.util.release_interface(d, 2)
except Exception as e:
    print('claim 2 FAIL', type(e).__name__, str(e)[:120])