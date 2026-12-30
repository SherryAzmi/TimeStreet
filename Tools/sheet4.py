import bpy, array
names = ['pw_%02d' % i for i in range(1, 11)]
W,H = 320,480; C=5; R=2
sheet = bpy.data.images.new('s', W*C, H*R, alpha=True)
buf = array.array('f', [0.2])*(W*C*H*R*4)
for i,n in enumerate(names):
    im = bpy.data.images.load(r'C:\ohq\unreal\Shahrat\Tools\shots\%s.png' % n)
    px = array.array('f', [0.0])*(W*H*4); im.pixels.foreach_get(px)
    col, row = i%C, R-1 - i//C
    for y in range(H):
        d = ((row*H+y)*W*C + col*W)*4
        buf[d:d+W*4] = px[y*W*4:(y+1)*W*4]
sheet.pixels.foreach_set(buf)
sheet.filepath_raw = r'C:\ohq\unreal\Shahrat\Tools\shots\s_people.png'; sheet.file_format='PNG'; sheet.save(); print('SHEET_OK')
