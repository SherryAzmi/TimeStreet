import bpy, numpy as np, glob, os
for f in sorted(glob.glob('skin/*.png')):
    im = bpy.data.images.load(os.path.abspath(f)); im.colorspace_settings.name = 'Non-Color'
    a = np.array(im.pixels[:], dtype=np.float32).reshape(-1, 4)[:, :3]
    mx, mn = a.max(1), a.min(1); s = (mx - mn) / np.maximum(mx, 1e-4)
    skin = (a[:,0] > a[:,1]) & (a[:,1] > a[:,2]) & (s > .15) & (s < .65) & (mx > .3)
    print(os.path.basename(f), im.size[:], 'mean', a.mean(0).round(3), 'median', np.median(a,0).round(3), 'skin%', round(skin.mean()*100,1), 'skin median', np.median(a[skin],0).round(3) if skin.any() else None)
