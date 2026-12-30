"""Which voice clips play during the opening and a talk with Dad."""
import time, hashlib, os, drv
src = open('story_test.py', encoding='utf8').read()
exec(src[:src.index("which = sys.argv")])
names = {}
mk = open('make_voice.py', encoding='utf8').read()
exec(mk[mk.index('NARRATOR = ['):mk.index('PIPER =')])
for who, L in (('N', NARRATOR), ('D', DAD)):
    for t in L: names['V_' + hashlib.md5((who + '|' + t).encode()).hexdigest()[:12]] = who + ' ' + t
P = """print(' '.join(c.get_editor_property('sound').get_name() for c in unreal.ObjectIterator(unreal.AudioComponent)
      if c.get_world() == w and c.is_playing() and c.get_editor_property('sound') and c.get_editor_property('sound').get_name().startswith('V_')) or '-')"""
said = []
def listen(seconds):
    end_ = time.time() + seconds
    while time.time() < end_:
        for n in drv.run(H + P).split():
            if n in names and names[n] not in said: said.append(names[n]); print('SAID', names[n], flush=True)
        time.sleep(0.4)
print('--- opening')
ed("unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
time.sleep(1); ev("GS.get_game_instance(w).reset_progress()"); listen(42); end()
print('--- talk (try 3)'); said.clear()
begin(2); time.sleep(1)
ev("""sd = one(unreal.TSScenarioDirector); p = pc.get_controlled_pawn()
p.set_actor_location(sd.father.get_actor_location() + unreal.Vector(-170, 120, 0), False, True)
sd.father.interact(p)""")
listen(5); ev("one(unreal.TSScenarioDirector).choose_talk(0)"); listen(6)
end()
