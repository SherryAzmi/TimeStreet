import bpy, os, numpy as np
im = bpy.data.images.load(os.path.abspath('skin/dad_new_small.png')); a = np.array(im.pixels[:]).reshape(1024, 1024, 4)[1024-120:, 330:540]
o = bpy.data.images.new('c', 210, 120); o.pixels = a.ravel(); o.scale(840, 480); o.filepath_raw = os.path.abspath('skin/eyes.png'); o.file_format = 'PNG'; o.save()
