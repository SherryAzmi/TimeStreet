"""Lowest foot point of each animation relative to the actor's floor (uses the temporary sheet actors)."""
import unreal
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
rows = [['Idle', 'Idle2', 'Talk', 'Walk', 'Walk', 'Run', 'Reach', 'PhoneStand'],
        ['PhoneWalk', 'PhoneTalk', 'PressButton', 'PressButton', 'PickUp', 'Sit', 'GetUp', 'HitByCar']]
for a in EAS.get_all_level_actors():
    l = a.get_actor_label()
    if l.startswith('TMP_sheet_') and l[10].isdigit():
        r, i = int(l[10]), int(l[12])
        c = a.skeletal_mesh_component
        z0 = a.get_actor_location().z
        z = {b: c.get_socket_location(b).z - z0 for b in ('LeftToeBase', 'RightToeBase', 'LeftFoot', 'RightFoot', 'Hips')}
        print(rows[r][i], 'toe %.1f ankle %.1f hips %.1f' % (min(z['LeftToeBase'], z['RightToeBase']), min(z['LeftFoot'], z['RightFoot']), z['Hips']))
