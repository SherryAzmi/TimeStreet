import aud, numpy as np, glob, os, sys
N='C C# D D# E F F# G G# A A# B'.split(); maj=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]); mnr=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
for p in sorted(glob.glob('C:/ohq/unreal/Shahrat/ImportFiles/Freesound/*.mp3')):
    s=aud.Sound(p); r=s.specs[0]; d=s.rechannel(1).data()[:,0]; n=len(d); w=max(1,n//24)
    e=[np.sqrt((d[i*w:(i+1)*w]**2).mean()+1e-12) for i in range(24)]; db=' '.join('%d'%round(20*np.log10(x)) for x in e)
    x=d[:int(r*60)]; F=8192; c=np.zeros(12); cen=[]
    for i in range(0,max(1,len(x)-F),F):
        m=np.abs(np.fft.rfft(x[i:i+F]*np.hanning(len(x[i:i+F])),F)); f=np.fft.rfftfreq(F,1/r); k=(f>80)&(f<2000); np.add.at(c,(np.round(12*np.log2(f[k]/261.63)).astype(int)%12),m[k]**1.2); cen.append((f*m).sum()/(m.sum()+1e-9))
    b=max([(np.corrcoef(np.roll(q,i),c)[0,1],N[i]+t) for i in range(12) for q,t in((maj,''),(mnr,'m'))])
    print('L',os.path.basename(p)[:-4],'%.1fs pk%.2f cen%d %s'%(n/r,abs(d).max(),np.median(cen),b[1]),'|',db)
