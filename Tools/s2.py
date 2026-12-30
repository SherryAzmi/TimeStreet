import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
GS = unreal.GameplayStatics
car = GS.get_all_actors_of_class(w, unreal.TSStoryCar)[0]
c = GS.get_all_actors_of_class(w, unreal.TSTrafficController)[0]
gm = GS.get_game_mode(w)
print('t=%.1f %s left=%.1f isgreen=%s v=%.0f d=%.0f brake=%s maxv=%s' % (gm.get_elapsed(), c.get_state(), c.get_time_left_in_state(), c.is_car_green(), car.get_speed(), car.get_distance(), car.get_editor_property('brake'), car.get_editor_property('max_speed')))
