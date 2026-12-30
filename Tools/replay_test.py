"""The dreams before try 2 and try 3 replay the last death. Fails the current round, lets the level reload, shoots the dream.
Usage: replay_test.py 1  (dream before try 2)  /  replay_test.py 2  (before try 3). Shots: shots/dr_rp*.png"""
import sys, time, glob, os, shutil, drv
src = open('story_test.py', encoding='utf8').read()
exec(src[:src.index("which = sys.argv")])
k = int(sys.argv[1]) if len(sys.argv) > 1 else 1
begin(k - 1); wait(1)
ev("gi = GS.get_game_instance(w); gm.fail_round(unreal.Text('test'))")
# wait for the reload: the world time starts again from zero
time.sleep(2.0)
for i in range(60):
    t = now()
    if 0 <= t < 2.0: break
    time.sleep(0.3)
t0 = now()
for j, dt in enumerate((1.0, 3.0, 5.5, 8.0, 10.0, 11.5, 13.0)):
    while 0 <= now() < t0 + dt: time.sleep(0.1)
    shot('rp%d_%d' % (k, j))
ev("print('round', str(gm.get_round_state()))")
end()
