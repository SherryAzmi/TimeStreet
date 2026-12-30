import bpy, array
names = ['tex/Image_%d' % i for i in range(10)]
S = 300; C = 5; R = 2
sheet = bpy.data.images.new('s', S*C, S*R, alpha=True)
buf = array.array('f', [0.2])*(S*C*S*R*4)
for i, n in enumerate(names):
    im = bpy.data.images.load(r'C:\ohq\unreal\Shahrat\Tools\shots\%s.png' % n)
    im.scale(S, S)
    px = array.array('f', [0.0])*(S*S*4); im.pixels.foreach_get(px)
    col, row = i % C, R-1 - i//C
    for y in range(S):
        d = ((row*S+y)*S*C + col*S)*4
        buf[d:d+S*4] = px[y*S*4:(y+1)*S*4]
sheet.pixels.foreach_set(buf)
sheet.filepath_raw = r'C:\ohq\unreal\Shahrat\Tools\shots\s_tex.png'; sheet.file_format='PNG'; sheet.save(); print('SHEET_OK')
