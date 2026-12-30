import bpy, array, sys, glob, os
args = sys.argv[sys.argv.index('--')+1:]
out, names = args[0], args[1:]
W,H = 960,540; R=(len(names)+1)//2
sheet = bpy.data.images.new('s', W*2, H*R, alpha=True)
buf = array.array('f', [0.25])*(W*2*H*R*4)
for i,n in enumerate(names):
    p = r'C:\ohq\unreal\Shahrat\Tools\shots\%s.png' % n
    if not os.path.exists(p): continue
    im = bpy.data.images.load(p); w,h = im.size
    s = min(W/w, H/h); nw,nh = int(w*s), int(h*s); im.scale(nw,nh)
    px = array.array('f', [0.0])*(nw*nh*4); im.pixels.foreach_get(px)
    for k in range(3, len(px), 4): px[k] = 1.0
    col, row = i%2, R-1 - i//2
    for y in range(nh):
        d = ((row*H+y)*W*2 + col*W)*4
        buf[d:d+nw*4] = px[y*nw*4:(y+1)*nw*4]
sheet.pixels.foreach_set(buf)
sheet.filepath_raw = r'C:\ohq\unreal\Shahrat\Tools\shots\%s.png' % out; sheet.file_format='PNG'; sheet.save()
print('SHEET_OK')
