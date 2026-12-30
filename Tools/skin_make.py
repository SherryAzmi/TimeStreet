"""Dad's skin -> the kid's average skin tone. Only averages of the kid's texture are used."""
import bpy, numpy as np, os
im = bpy.data.images.load(os.path.abspath('skin/dad_Ch01_1001_Diffuse.png')); im.colorspace_settings.name = 'Non-Color'
W, H = im.size; a = np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4); a = a[::-1].copy()      # top row first
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
kid = lin(np.array([.904, .626, .502])); k = W / 1024
yy, xx = np.mgrid[0:H, 0:W] / k
eyes = (xx > 340) & (yy < 112) & (xx < np.interp(yy, [0, 30, 62, 90, 112], [529, 521, 507, 485, 440]))
R = {'head': (xx > 440) & (yy < 372) & ~eyes, 'hands': (xx > 500) & (yy > 338) & (yy < 540), 'arms': (xx < 385) & (yy < 232) & ~((xx > 335) & (yy < 112))}
rgb = a[..., :3]; r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
warm = np.clip(((r - b) / np.maximum(r, 1e-3) - .07) / .08, 0, 1); warm = warm * warm * (3 - 2 * warm)
out = lin(rgb); done = np.zeros((H, W), bool)
sample = {'head': (xx > 680) & (xx < 800) & (yy > 60) & (yy < 330), 'hands': R['hands'] & (yy > 400) & (yy < 490) & (xx > 600), 'arms': (xx < 360) & (yy > 40) & (yy < 170)}
for n in ('head', 'arms', 'hands'):
    s = sample[n] & (warm > .9) & (r > .45); med = np.median(lin(rgb[s]), 0); w = np.where(R[n] & ~done, warm, 0)[..., None]
    print('SKIN', n, 'was', srgb(med).round(3)); out = out * (1 - w) + w * out * (kid / med); done |= R[n]
    print('SKIN', n, 'now', srgb(np.median(out[s], 0)).round(3))
a[..., :3] = np.clip(srgb(np.clip(out, 0, 1)), 0, 1)
o = bpy.data.images.new('o', W, H); o.colorspace_settings.name = 'Non-Color'; o.pixels = a[::-1].ravel(); o.filepath_raw = os.path.abspath('skin/T_Father_Skin.png'); o.file_format = 'PNG'; o.save()
o.scale(1024, 1024); o.filepath_raw = os.path.abspath('skin/dad_new_small.png'); o.save()
