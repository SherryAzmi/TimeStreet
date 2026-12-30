import json, time, os, drv
p='shots/v_final.png'
if os.path.exists(p): os.remove(p)
vp=open('vshot2.py').read()
json.dump({'from':(-10200,2500,330),'to':(-11200,300,60),'name':'v_final'}, open('shots/view.json','w'))
drv.run(vp); time.sleep(8)
os.remove(p) if os.path.exists(p) else None
drv.run(vp)
for i in range(30):
    if os.path.exists(p): break
    time.sleep(1)
time.sleep(3); print(os.path.exists(p))
