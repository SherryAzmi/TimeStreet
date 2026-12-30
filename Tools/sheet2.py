import bpy, array
names = ['end_clean_a','end_clean_b','end_cost_a','end_cost_b','end_hit_a','end_hit_b']
W,H = 960,540; R=3
sheet = bpy.data.images.new('s', W*2, H*R, alpha=True)
buf = array.array('f', [0.0])*(W*2*H*R*4)
for i,n in enumerate(names):
    im = bpy.data.images.load(r'C:\ohq\unreal\Shahrat\Tools\shots\%s.png' % n)
    w,h = im.size
    if (w,h)!=(W,H): im.scale(W,H)
    px = array.array('f', [0.0])*(W*H*4); im.pixels.foreach_get(px)
    col, row = i%2, R-1 - i//2
    for y in range(H):
        d = ((row*H+y)*W*2 + col*W)*4
        buf[d:d+W*4] = px[y*W*4:(y+1)*W*4]
sheet.pixels.foreach_set(buf)
sheet.filepath_raw = r'C:\ohq\unreal\Shahrat\Tools\shots\sheet_end.png'; sheet.file_format='PNG'; sheet.save()
print('SHEET_OK')
