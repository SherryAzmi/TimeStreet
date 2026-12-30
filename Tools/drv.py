import subprocess, sys, time, re
PY = r"C:\Program Files\Epic Games\UE_5.6\Engine\Binaries\ThirdParty\Python3\Win64\python.exe"
sys.path.insert(0, r"C:\Program Files\Epic Games\UE_5.6\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
import remote_execution as rex
_r = rex.RemoteExecution(); _r.start()
_t = time.time()
while not _r.remote_nodes and time.time() - _t < 60: time.sleep(0.3)
_r.open_command_connection(_r.remote_nodes[0])
def run(code, name=None):
    res = _r.run_command(code, unattended=True, exec_mode=rex.MODE_EXEC_FILE)
    txt = "\n".join(o.get("output", "") for o in res.get("output", []))
    if not res.get("success"): txt += "\nERR:" + str(res.get("result"))[:300]
    return txt.strip()
HDR = """import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
GS = unreal.GameplayStatics
gm = GS.get_game_mode(w)
one = lambda c: GS.get_all_actors_of_class(w, c)[0]
car = one(unreal.TSStoryCar); ctrl = one(unreal.TSTrafficController); sd = one(unreal.TSScenarioDirector); bal = one(unreal.TSBalloon)
father = [a for a in GS.get_all_actors_of_class(w, unreal.TSStoryCharacter) if 'Father' in [str(t) for t in a.tags]][0]
"""
SAMP = HDR + """print('T=%.1f|%s|%s %.1f|v=%.0f d=%.0f blk=%s|%s|%s y=%.0f|%s|%s' % (gm.get_elapsed(), str(gm.get_round_state()).split('.')[-1].split(':')[0], str(ctrl.get_state()).split('.')[-1].split(':')[0], ctrl.get_time_left_in_state(), car.get_speed(), car.get_distance(), car.was_blocked(), str(bal.get_balloon_state()).split('.')[-1].split(':')[0], str(father.get_char_state()).split('.')[-1].split(':')[0], father.get_actor_location().y, str(sd.get_phase()).split('.')[-1].split(':')[0], str(gm.get_center_message()).replace(chr(10),' / ')))"""
ACTS = {
 'balloon': 'bal.interact(None)',
 'father': 'father.interact(None)',
 'button': "b=[a for a in GS.get_all_actors_of_class(w, unreal.TSCrosswalkButton)][0]; b.interact(None); print('pressed')",
 'box': """bins=[a for a in GS.get_all_actors_of_class(w, unreal.StaticMeshActor) if 'Blocker' in [str(t) for t in a.tags] and 'Bin' in a.get_actor_label()]
b=bins[0]; b.set_actor_location(unreal.Vector(-11185,1100,60), False, True); print('moved', b.get_actor_label())""",
}
def ensure_stopped():
    run(open('sim_stop.py').read())
    for i in range(60):
        r = run("import unreal\nprint(unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())")
        if 'False' in r: break
        time.sleep(0.5)
    time.sleep(2)

def test(title, actions, until=56):
    print('=== ' + title)
    ensure_stopped()
    run(open('sim_start.py').read()); time.sleep(8)
    print(run(HDR + "gi=GS.get_game_instance(w); gi.reset_progress(); gm.start_round()"))
    pending = sorted(actions)
    last = -1
    while True:
        out = run(SAMP)
        m = re.search(r'T=([\d.]+)', out)
        if not m:
            fails = globals().get('fails', 0) + 1; globals()['fails'] = fails
            if fails > 15: print('?', out[:200]); break
            time.sleep(1); continue
        t = float(m.group(1))
        if int(t) % 3 == 0 and int(t) != last or t > until: print(out); last = int(t)
        while pending and t >= pending[0][0]:
            at, nm = pending.pop(0)
            print('  >> action', nm, 'at', t, run(HDR + ACTS[nm]))
        if t > until or any(k in out for k in ('|FAILED|','|WON|','GAME_OVER')): print(out); break
if __name__ == '__main__':
    which = sys.argv[1]
    plans = {
     '1': ('do nothing', []),
     '2': ('balloon at 10s', [(10, 'balloon')]),
     '3': ('balloon after float', [(35, 'balloon')]),
     '4': ('talk opens', [(20, 'father')]),
     '5': ('crosswalk button', [(20, 'button')]),
     '6': ('box in lane', [(20, 'box')]),
    }
    test(*plans[which])
