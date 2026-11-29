import sys, usb.core, usb.util
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
devs = list(usb.core.find(find_all=True, idVendor=0x1209) or [])
print('found', len(devs))
for d in devs:
    print('VID:%04X PID:%04X bus=%s addr=%s speed=%s' % (d.idVendor, d.idProduct, d.bus, d.address, getattr(d,'speed',None)))
    try:
        print('  manuf:', usb.util.get_string(d, d.iManufacturer))
        print('  product:', usb.util.get_string(d, d.iProduct))
    except Exception as e:
        print('  strings unavailable:', e)
    for cfg in d:
        print('  config', cfg.bConfigurationValue, 'interfaces', cfg.bNumInterfaces)
        for intf in cfg:
            print('    intf %d alt %d class=%02X sub=%02X proto=%02X ep=%d' % (intf.bInterfaceNumber, intf.bAlternateSetting, intf.bInterfaceClass, intf.bInterfaceSubClass, intf.bInterfaceProtocol, intf.bNumEndpoints))