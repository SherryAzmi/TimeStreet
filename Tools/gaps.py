import aud, numpy as np, sys
for m in sys.argv[sys.argv.index('--')+1:]:
    s=aud.Sound('C:/ohq/unreal/Shahrat/Tools/shots/film_%s.wav'%m); r=s.specs[0]; d=s.rechannel(1).data()[:,0]; w=int(r*.002); n=len(d)//w
    e=abs(d[:n*w]).reshape(n,w).max(1); z=e<1e-6; g=[]; i=0
    while i<n:
        if z[i]:
            j=i
            while j<n and z[j]: j+=1
            g.append((round(i*.002,2),round((j-i)*2))); i=j
        i+=1
    k=np.where(abs(np.diff(d))>.35)[0]/r; print('G',m,'%.0fs'%(len(d)/r),'dead gaps (at s, ms):',len(g),g[:14],'| clicks',len(k),sorted(set(np.round(k,1)))[:12],'clipped',int((abs(d)>=.999).sum()))
