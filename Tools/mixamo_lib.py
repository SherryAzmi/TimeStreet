"""Helpers shared by the Mixamo import / swap-in scripts (run inside the Unreal editor)."""
import unreal, os

SRC = 'C:/ohq/unreal/Shahrat/ImportFiles/Mixamo'
DST = '/Game/TimeGame/Characters/Mixamo'
V = unreal.Vector
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
EAL = unreal.EditorAssetLibrary

# who is who: actor label in the level -> file name stem of the character (ImportFiles/Mixamo/<stem>.fbx)
ROLES = ['Father', 'Mother', 'Passerby', 'Waiting_E1', 'Waiting_E2', 'Waiting_E3', 'Waiting_W1', 'Waiting_W2', 'Waiting_W3']
# animations every character shares (ImportFiles/Mixamo/Anim_<name>.fbx)
ANIMS = ['Idle', 'Walk', 'Run', 'Fall', 'GetUp', 'Idle2', 'Talk']

def level_actors():
    return {a.get_actor_label(): a for a in EAS.get_all_level_actors()}

def fbx_options(skeleton=None, animation=False):
    ui = unreal.FbxImportUI()
    ui.set_editor_property('import_mesh', not animation)
    ui.set_editor_property('import_as_skeletal', True)
    ui.set_editor_property('import_materials', not animation)
    ui.set_editor_property('import_textures', not animation)
    ui.set_editor_property('import_animations', animation)
    ui.set_editor_property('create_physics_asset', not animation)
    ui.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_ANIMATION if animation else unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    if skeleton is not None:
        ui.set_editor_property('skeleton', skeleton)
    if animation:
        ui.anim_sequence_import_data.set_editor_property('import_uniform_scale', 1.0)
    return ui

def import_fbx(path, dest_path, dest_name, options):
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', path)
    t.set_editor_property('destination_path', dest_path)
    t.set_editor_property('destination_name', dest_name)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', True)
    t.set_editor_property('save', True)
    t.set_editor_property('options', options)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    return [str(p) for p in t.get_editor_property('imported_object_paths')]

def load(path):
    return unreal.load_asset(path) if EAL.does_asset_exist(path) else None

def assign(actor, mesh, anims, scale=1.0):
    """Give a story character a real skinned mesh with animations (the static placeholder person gets hidden)."""
    m = actor.get_editor_property('mesh')
    m.set_skeletal_mesh_asset(mesh)
    m.set_relative_scale3d(V(scale, scale, scale))
    m.set_relative_location(V(0, 0, -90), False, False)
    m.set_relative_rotation(unreal.Rotator(pitch=0, yaw=-90, roll=0), False, False)
    for prop, key in (('idle_anim', 'Idle'), ('walk_anim', 'Walk'), ('run_anim', 'Run'), ('fall_anim', 'Fall'), ('get_up_anim', 'GetUp')):
        actor.set_editor_property(prop, anims.get(key))
    actor.set_editor_property('walk_anim_speed', 150.0)   # Mixamo's own walking / running pace, so the feet do not slide
    actor.set_editor_property('run_anim_speed', 400.0)
    cap = actor.get_editor_property('capsule')
    cap.set_capsule_size(34, 90, True)

def revert_to_static(actor):
    """Back to the static scanned person (mesh removed, animations cleared)."""
    m = actor.get_editor_property('mesh')
    m.set_skeletal_mesh_asset(None)
    m.set_relative_location(V(0, 0, -90), False, False)
    for prop in ('idle_anim', 'walk_anim', 'run_anim', 'fall_anim', 'get_up_anim'):
        actor.set_editor_property(prop, None)
