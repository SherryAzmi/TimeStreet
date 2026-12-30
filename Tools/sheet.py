import bpy, os
names = ['v_main','d1','d2','d3','d4','d5','v_door','v_verge']
W,H = 960,540
sheet = bpy.data.images.new('s', W*2, H*4, alpha=True)
import array
buf = array.array('f', [0.0])*(W*2*H*4*4)
for i,n in enumerate(names):
    im = bpy.data.images.load(r'C:\ohq\unreal\Shahrat\Tools\shots\%s.png' % n)
    px = array.array('f', [0.0])*(W*H*4); im.pixels.foreach_get(px)
    col, row = i%2, 3 - i//2
    for y in range(H):
        d = ((row*H+y)*W*2 + col*W)*4
        buf[d:d+W*4] = px[y*W*4:(y+1)*W*4]
sheet.pixels.foreach_set(buf)
sheet.filepath_raw = r'C:\ohq\unreal\Shahrat\Tools\shots\sheet.png'; sheet.file_format='PNG'; sheet.save()
print('SHEET_OK')
