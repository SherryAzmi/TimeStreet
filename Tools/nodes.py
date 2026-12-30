import sys, time
sys.path.insert(0, r"C:\Program Files\Epic Games\UE_5.6\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
import remote_execution as rex
CODE = """import unreal, os
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ar = unreal.AssetRegistryHelpers.get_asset_registry()
dirty = unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if hasattr(unreal.EditorLoadingAndSavingUtils, 'get_dirty_content_packages') else []
print('pid', os.getpid(), 'world', w.get_name(), 'dirty', len(dirty))
print([p.get_name() for p in dirty][:12])
for d in ['/Game/Fab', '/Game/Characters']:
    names = sorted(set(str(a.package_path) for a in ar.get_assets_by_path(d, True) if str(a.asset_class_path.asset_name) in ('SkeletalMesh', 'StaticMesh', 'AnimSequence')))
    print(d, [n for n in names if 'oy' in n or 'ffice' in n or 'eople' in n][:8])
"""
r = rex.RemoteExecution(); r.start()
t = time.time()
while time.time() - t < 8: time.sleep(0.5)
print('nodes', len(r.remote_nodes))
for n in r.remote_nodes:
    r.open_command_connection(n)
    res = r.run_command(CODE, unattended=True, exec_mode=rex.MODE_EXEC_FILE)
    print('--- node', n.get('node_id', '')[:8], n.get('project_name'), n.get('machine'))
    print("\n".join(o.get('output', '') for o in res.get('output', [])))
    if not res.get('success'): print('ERR', str(res.get('result'))[:300])
    r.close_command_connection()
r.stop()
