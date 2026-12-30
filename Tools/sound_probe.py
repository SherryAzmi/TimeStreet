"""Which sounds are really playing in a running round (every audio component that is active)."""
import time
src = open('story_test.py', encoding='utf8').read()
exec(src[:src.index("which = sys.argv")])
P = """for c in unreal.ObjectIterator(unreal.AudioComponent):
    if c.get_world() == w and c.is_playing():
        s = c.get_editor_property('sound')
        print('PLAYING', s.get_name() if s else None, 'vol', round(c.get_editor_property('volume_multiplier'), 2), c.get_owner().get_actor_label() if c.get_owner() else '-')"""
begin(0)
for t in (1, 12, 20):
    time.sleep(t if t == 1 else 8)
    print('--- sample'); print(drv.run(H + P))
end()
