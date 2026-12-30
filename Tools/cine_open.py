from cine_lib import *
play(); ev("GS.get_game_instance(w).reset_progress()")
t0 = now()
for dt, n in ((2, 'o1'), (5, 'o2'), (9.5, 'o3'), (13.2, 'o4'), (21, 'o5'), (27, 'o6')): at(t0 + dt, n)
last = ''; e = time.time() + 45; n = 0
while time.time() < e:
    r = drv.run(H + VIEW); k = r.split('cam')[-1]
    if k != last and 'TSPlayer' in r: print(r)
    last = k
    if 'TSPlayer' in r and n < 5 and 'cam [-8' in r and 'pitch 72' not in r and 'pitch 75' not in r: shot('w%d' % n); n += 1
    if 'RUNNING' in r and n >= 3: break
    time.sleep(.15)
time.sleep(1.5); shot('w_play'); stop()
