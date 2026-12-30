import unreal
print('content dir', unreal.Paths.project_content_dir())
print('project', unreal.Paths.get_project_file_path())
p = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())
print(p)
