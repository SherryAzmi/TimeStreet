import unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
GS = unreal.GameplayStatics
car = GS.get_all_actors_of_class(w, unreal.TSStoryCar)[0]
p = car.get_editor_property('path_actor')
sp = p.get_editor_property('spline')
print('ctrl', car.get_editor_property('controller'), 'idx', car.get_editor_property('stop_point_index'))
print('npts', sp.get_number_of_spline_points(), 'len', sp.get_spline_length())
for i in range(sp.get_number_of_spline_points()):
    print(i, sp.get_distance_along_spline_at_spline_point(i), sp.get_location_at_spline_point(i, unreal.SplineCoordinateSpace.WORLD))
