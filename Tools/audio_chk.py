import time, drv
H = """import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
GS = unreal.GameplayStatics
"""
def ev(code):
    r = drv.run(H + code)
    if r: print(r[:700])
drv.run("import unreal\nunreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
for i in range(40):
    time.sleep(0.5)
    if 'x' in drv.run(H + "print('x' if w else '')"): break
time.sleep(10)   # inside the dream
ev("""amb = GS.get_all_actors_of_class(w, unreal.AmbientSound)
print('ambient actors', len(amb), [ (a.get_actor_label(), a.get_component_by_class(unreal.AudioComponent).is_playing()) for a in amb])
car = GS.get_all_actors_of_class(w, unreal.TSStoryCar)[0]
ac = car.get_components_by_class(unreal.AudioComponent)
print('car audio components', [(c.get_name(), c.is_playing(), c.sound.get_name() if c.sound else None) for c in ac])
allac = [c for a in GS.get_all_actors_of_class(w, unreal.Actor) for c in a.get_components_by_class(unreal.AudioComponent) if c.is_playing()]
print('audio components playing right now:', len(allac), sorted(set(c.sound.get_name() for c in allac if c.sound)))
print('sound mix/volumes ok; master', GS.get_game_instance(w).master_volume)""")
time.sleep(14)
ev("""allac = [c for a in GS.get_all_actors_of_class(w, unreal.Actor) for c in a.get_components_by_class(unreal.AudioComponent) if c.is_playing()]
print('later (near the accident):', sorted(set(c.sound.get_name() for c in allac if c.sound)))""")
drv.run("import unreal\nunreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")
