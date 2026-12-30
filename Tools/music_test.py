"""Which music plays: the round, after the save, and when the car comes."""
import time, drv
src = open('story_test.py', encoding='utf8').read()
exec(src[:src.index("which = sys.argv")])
P = """print(' '.join(sorted(c.get_editor_property('sound').get_name() for c in unreal.ObjectIterator(unreal.AudioComponent)
      if c.get_world() == w and c.is_playing() and c.get_editor_property('sound') and 'Music' in c.get_editor_property('sound').get_name())) or '-')"""
begin(0); time.sleep(3); print('MUSIC round:', drv.run(H + P))
ev("one(unreal.TSBalloon).interact(pc.get_controlled_pawn())")
time.sleep(3); print('MUSIC saved:', drv.run(H + P))
seen = ''
for i in range(60):
    r = drv.run(H + P)
    if 'Sad' in r: time.sleep(4); print('MUSIC car coming:', drv.run(H + P)); break
    time.sleep(1)
end()
