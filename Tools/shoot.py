import json, time, os, drv
views = {
 'v_main': ((-10200,2500,330),(-11200,300,60)),
 'd1': ((-10100,1900,260),(-10450,600,100)),
 'd2': ((-10250,900,170),(-10430,430,150)),
 'd3': ((-9900,600,180),(-10900,600,100)),
 'd4': ((-10400,2100,150),(-11185,900,100)),
 'd5': ((-10900,1000,120),(-11185,560,60)),
 'v_door': ((-10050,3200,175),(-10500,1000,90)),
 'v_verge': ((-10150,-1000,200),(-10800,-3000,40)),
}
vp = open('vshot2.py').read()
for n,(f,t) in views.items():
    p = 'shots/%s.png' % n
    if os.path.exists(p): os.remove(p)
    json.dump({'from':f,'to':t,'name':n}, open('shots/view.json','w'))
    print(drv.run(vp))
    time.sleep(2)
    for i in range(30):
        if os.path.exists(p): break
        time.sleep(1)
    time.sleep(2)
    print(n, os.path.exists(p))
