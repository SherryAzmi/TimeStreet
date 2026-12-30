import aud, numpy as np, sys, os
for m in sys.argv[sys.argv.index('--')+1:]:
    s=aud.Sound('C:/ohq/unreal/Shahrat/Tools/shots/film_%s.wav'%m); r=s.specs[0]; d=s.rechannel(1).data()[:,0]; n=int(r)
    f=np.fft.rfftfreq(n,1/r); out=[]
    for i in range(len(d)//n):
        x=d[i*n:(i+1)*n]; S=np.abs(np.fft.rfft(x))**2; T=S.sum()+1e-12; out.append('%d:%d/%.2f[%d%d%d]'%(i,round(20*np.log10(np.sqrt((x**2).mean())+1e-9)),abs(x).max(),9.9*S[f<150].sum()/T,9.9*S[(f>=150)&(f<2000)].sum()/T,9.9*S[f>=2000].sum()/T))
    print('W',m,'%.1fs clipped %d'%(len(d)/r,(abs(d)>=.999).sum()),' '.join(out))
