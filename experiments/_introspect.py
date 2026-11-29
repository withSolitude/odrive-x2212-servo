import sys, inspect
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import odrive, fibre, fibre.discovery as D
print('== odrive.find_any ==')
print(inspect.getsource(odrive.find_any))
print('== fibre.find_any sig ==', inspect.signature(fibre.find_any))
print('== discovery.find_sync sig ==', inspect.signature(D.find_sync))
print([n for n in dir(D) if not n.startswith('_')])