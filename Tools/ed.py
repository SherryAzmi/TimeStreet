t=open('furnish.py').read()
t=t.replace("print('pieces', cnt[0])", """# wooden floor boards
for x0, x1, y0, y1 in ((-9240, -8110, 2210, 3290), (-9890, -9240, 2210, 4390)):
    y = y0
    while y < y1:
        w = min(24, y1 - y); x = x0; first = True
        while x < x1:
            l = min(x1 - x, random.uniform(120, 260) if first else 300); first = False
            a = box('Plank', x + l / 2, y + w / 2, 0, l - .5, w - .5, .4, random.choice(['plankA', 'plankB', 'plankC'])); a.static_mesh_component.set_cast_shadow(False); x += l
        y += 24
# lamp over the family table, beanbag by the window
cyl('PendantCord', tx, ty, 205, 1.5, 1.5, 88, 'black'); cyl('PendantShade', tx, ty, 182, 46, 46, 24, 'shade'); light('PendantLight', tx, ty, 168, 900, 700)
fit(SPH, 'Beanbag', -8330, 3010, -6, 95, 95, 62, 'red'); fit(SPH, 'BeanbagTop', -8305, 3010, 22, 62, 70, 52, 'red')
print('pieces', cnt[0])""")
t=t.replace("leaf=(.05, .17, .05)", "plankA=(.30, .175, .09), plankB=(.255, .145, .072), plankC=(.335, .20, .11), leaf=(.05, .17, .05)")
t=t.replace("2660, 0.2, 0, 1.0)", "2660, 0.6, 0, 1.0)").replace("4120, 0.2, 90", "4120, 0.6, 90")
open('furnish.py','w').write(t)
