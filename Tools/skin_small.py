import bpy, os
im = bpy.data.images.load(os.path.abspath('skin/dad_Ch01_1001_Diffuse.png')); im.scale(1024, 1024); im.filepath_raw = os.path.abspath('skin/dad_small.png'); im.file_format = 'PNG'; im.save()
