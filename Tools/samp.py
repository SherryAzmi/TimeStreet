import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
GS = unreal.GameplayStatics
def one(c): 
    l = GS.get_all_actors_of_class(w, c); return l[0] if l else None
gm = GS.get_game_mode(w)
car = one(unreal.TSStoryCar); ctrl = one(unreal.TSTrafficController); sd = one(unreal.TSScenarioDirector)
bal = one(unreal.TSBalloon)
fa = [a for a in GS.get_all_actors_of_class(w, unreal.TSStoryCharacter) if a.get_actor_label()=='Father'] if False else GS.get_all_actors_of_class(w, unreal.TSStoryCharacter)
father = [a for a in fa if 'Father' in [str(t) for t in a.tags]]
f = father[0] if father else None
print('t=%.1f st=%s | light=%s left=%.1f | car v=%.0f d=%.0f blk=%s | bal=%s | father=%s %s | phase=%s | gm=%s' % (
 gm.get_elapsed(), gm.get_round_state(), ctrl.get_state(), ctrl.get_time_left_in_state(), car.get_speed(), car.get_distance(), car.was_blocked(),
 bal.get_balloon_state(), f.get_char_state() if f else None, f.get_actor_location() if f else None, sd.get_phase(), gm.get_center_message()))
