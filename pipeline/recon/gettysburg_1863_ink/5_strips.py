"""Each 90 m of fence straightened into a strip, to read its mark."""
import pickle,cv2,numpy as np
from scipy.ndimage import gaussian_filter1d
D=np.load('D.npy').astype(np.float32); q=pickle.load(open('snap3.pkl','rb')); X=q['X']; cov=q['cov']; bad=q['bad']
# chains of on-ink edges within a fence line, cut in pieces ~75 px
P=[]
for li,(rec,o) in enumerate(q['L']):
    run=[]
    def flush(run):
        if len(run)<2: return
        p=X[run]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; L=s[-1]
        if L<14: return
        m=max(1,round(L/75))
        for i in range(m):
            t=np.arange(s[-1]*i/m,s[-1]*(i+1)/m,1.); P.append(dict(line=li,rec=rec,seq=i,of=m,run0=run[0],run1=run[-1],pts=np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])],a=s[-1]*i/m,b=s[-1]*(i+1)/m))
    for a,b in zip(o,o[1:]):
        k=(min(a,b),max(a,b))
        if k in cov and not bad[k] and cov[k]>.62: run= run+[b] if run else [a,b]
        else: flush(run); run=[]
    flush(run)
W=10; ds=np.arange(-W,W+.1,.5)
def straight(p,ext=0):
    T=np.gradient(gaussian_filter1d(p,8,axis=0,mode='nearest'),axis=0); T/=np.hypot(*T.T)[:,None]+1e-9; N=np.c_[-T[:,1],T[:,0]]; Q=p[:,None]+ds[None,:,None]*N[:,None]
    I=cv2.remap(D,Q[...,0].astype(np.float32),Q[...,1].astype(np.float32),cv2.INTER_CUBIC)
    J=gaussian_filter1d(gaussian_filter1d(I,8,axis=0,mode='nearest'),2,axis=1)-.012*np.abs(ds); S=J.copy(); B=np.zeros(J.shape,int)
    for i in range(1,len(J)):
        c=np.stack([np.r_[-9,S[i-1,:-1]]-.08,S[i-1],np.r_[S[i-1,1:],-9]-.08]); k=c.argmax(0); S[i]+=c.max(0); B[i]=k-1
    j=int(S[-1].argmax()); path=[j]
    for i in range(len(J)-1,0,-1): j=j+B[i,j]; path.append(j)
    path=gaussian_filter1d(np.array(path[::-1],float),6,mode='nearest'); off=np.interp(path,np.arange(len(ds)),ds)
    c=p+N*off[:,None]; Q=c[:,None]+np.arange(-6,6.1,.5)[None,:,None]*N[:,None]
    return cv2.remap(D,Q[...,0].astype(np.float32),Q[...,1].astype(np.float32),cv2.INTER_CUBIC),c
if __name__=='__main__':
    for z in P: z['I'],z['c']=straight(z['pts'])
    print(len(P),'pieces, km',sum(len(z['c']) for z in P)*1.21/1000); pickle.dump(P,open('pieces.pkl','wb'))
    rng=np.random.default_rng(7); idx=rng.permutation([i for i,z in enumerate(P) if len(z['c'])>40])[:260]; np.save('lab_idx.npy',idx)
    for s in range(4):
        rows=[]
        for r in range(13):
            row=[]
            for c in range(5):
                k=s*65+r*5+c; z=P[idx[k]]; m=np.clip(255-255*z['I'].T,0,255).astype(np.uint8)[:, :95]; m=cv2.copyMakeBorder(m,0,0,0,95-m.shape[1],cv2.BORDER_CONSTANT,value=200); m=cv2.resize(m,(95*4,25*3),interpolation=cv2.INTER_LINEAR); m=cv2.copyMakeBorder(m,2,2,34,2,cv2.BORDER_CONSTANT,value=230); cv2.putText(m,str(k),(1,24),0,.5,0,1,cv2.LINE_AA); row.append(m)
            rows.append(np.hstack(row))
        cv2.imwrite('lab%d.png'%s,np.vstack(rows))
