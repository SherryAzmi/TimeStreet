import aud, numpy as np
for m,ts in(('end',(17.7,23.3)),('dream',(19.8,33.6))):
    s=aud.Sound('C:/ohq/unreal/Shahrat/Tools/shots/film_%s.wav'%m); r=s.specs[0]; d=s.rechannel(1).data()[:,0]; k=np.where(abs(np.diff(d))>.35)[0]
    for i in k[:6]: print('C',m,round(i/r,3),[round(float(x),2) for x in d[i-5:i+7]])
