"""Dad's face shapes (from face/face.json) and a different idle for each person in the street. Rerunnable."""
import unreal, json
A = '/Game/TimeGame/Characters/Mixamo/Anims/'
m = unreal.load_asset('/Game/TimeGame/Characters/Mixamo/Father/Father')
d = json.load(open(r'C:\ohq\unreal\Shahrat\Tools\face\face.json'))
for n, v in d.items():
    print(n, len(v), 'moved', unreal.TSAnimTools.add_face_shape(m, n, [unreal.Vector(*p[:3]) for p in v], [unreal.Vector(*p[3:]) for p in v]))
print('saved mesh', unreal.EditorAssetLibrary.save_loaded_asset(m, False), 'morphs', [str(x) for x in m.get_all_morph_target_names()])
WHO = {'Mother': ('AS_Idle2', False), 'Passerby': ('AS_Crowd_Text', True), 'Waiting_E1': ('AS_Crowd_Watch', False), 'Waiting_E2': ('AS_PhoneStandTalk', True), 'Waiting_E3': ('AS_Crowd_Back', False),
       'Waiting_W1': ('AS_Crowd_Text', True), 'Waiting_W2': ('AS_Crowd_Back', False), 'Waiting_W3': ('AS_Crowd_Watch', False)}
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a, unreal.TSStoryCharacter):
        if a.get_actor_label() in WHO:
            an, ph = WHO[a.get_actor_label()]; a.set_editor_property('idle_anim', unreal.load_asset(A + an)); a.set_editor_property('texting_phone', ph)
        print(a.get_actor_label(), a.get_editor_property('idle_anim').get_name(), a.get_editor_property('texting_phone'), 'grip', a.get_editor_property('phone_offset').to_tuple())
print('level', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
