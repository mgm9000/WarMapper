"""Pieces still off the ink are looked for further away, among the ink no fence has claimed."""
import os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'2_snap.py')).read().split("X=cycle(X,((18,3.)")[0].replace("X=U0+total(U0)","X=U0+total(U0)")
exec(src)
extra=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'2_snap.py')).read(); exec(extra[extra.index("def cover("):extra.index("X=cycle(X,((18,3.)")])
q=pickle.load(open('snap.pkl','rb')); X=q['X']; K_full=K.copy(); render0=render
for rd in range(3):
    c=cover(X); on=c>.62
    # neighbours vote: a lone "on" between two "off" pieces is luck
    import collections; nb=collections.defaultdict(list)
    for i,(a,b) in enumerate(ls): nb[a].append(i); nb[b].append(i)
    c2=np.array([np.mean([c[j] for k in ls[i] for j in nb[k]]) for i in range(len(ls))]); bad=(c<=.62)|(c2<.5)
    R=np.zeros(D.shape,np.uint8)
    for i in np.flatnonzero(~bad): a,b=ls[i]; cv2.line(R,tuple(np.int32(X[a]*8)),tuple(np.int32(X[b]*8)),1,9,cv2.LINE_8,3)
    KR=cv2.GaussianBlur(np.where(R>0,0,np.minimum(D,1)**1.3).astype(np.float32),(0,0),2.5)
    # components of bad pieces (joined through nodes)
    par={}
    def fnd(a):
        while par.setdefault(a,a)!=a: par[a]=par[par[a]]; a=par[a]
        return a
    for i in np.flatnonzero(bad): par[fnd(ls[i][0])]=fnd(ls[i][1])
    comp=collections.defaultdict(list)
    for i in np.flatnonzero(bad): comp[fnd(ls[i][0])].append(i)
    moved=0
    for k,I in comp.items():
        Ln=sum(np.hypot(*(X[ls[i][0]]-X[ls[i][1]])) for i in I)
        if Ln<90: continue
        nd=np.unique(ls[I]); lo=X[nd].min(0); hi=X[nd].max(0); 
        if (hi-lo).max()>1500: continue
        pad=12; T=np.zeros((int(hi[1]-lo[1])+2*pad+1,int(hi[0]-lo[0])+2*pad+1),np.uint8)
        for i in I: a,b=ls[i]; cv2.line(T,tuple(np.int32((X[a]-lo+pad)*8)),tuple(np.int32((X[b]-lo+pad)*8)),255,2,cv2.LINE_AA,3)
        T=cv2.GaussianBlur(T.astype(np.float32)/255,(0,0),2.5); S=70; x0,y0=(lo-pad).astype(int)
        if x0-S<0 or y0-S<0 or x0+T.shape[1]+S>D.shape[1] or y0+T.shape[0]+S>D.shape[0]: continue
        z=cv2.matchTemplate(KR[y0-S:y0+T.shape[0]+S,x0-S:x0+T.shape[1]+S],T,cv2.TM_CCORR_NORMED); yy,xx=np.mgrid[-S:S+1,-S:S+1]; z2=z-.0006*np.hypot(xx,yy); j=np.unravel_index(z2.argmax(),z2.shape); z3=z2.copy(); cv2.circle(z3,(int(j[1]),int(j[0])),12,-1,-1)
        if z2[j]-z3.max()>.015 and z2[j]>z2[S,S]+.05:
            d=np.array([xx[j],yy[j]]); inn=[n for n in nd if all(bad[m] for m in nb[n])]
            for n in inn: X[n]=X[n]+d
            moved+=1
    print('round',rd,'bad',bad.mean().round(3),'components',len(comp),'moved',moved)
    lock=~bad
    K=cv2.GaussianBlur(np.where(R>0,0,np.minimum(D,1)**1.3).astype(np.float32),(0,0),1.5)
    def render(X,_o=ls[bad]):
        R=np.zeros(D.shape,np.uint8)
        for a,b in _o: cv2.line(R,tuple(np.int32(X[a]*8)),tuple(np.int32(X[b]*8)),255,2,cv2.LINE_AA,3)
        return cv2.GaussianBlur(R.astype(np.float32)/255,(0,0),1.5)
    X=cycle(X,((14,.5),(9,.2),(6,.1)),lock=lock); render=render0; K=K_full
c=cover(X); ln=np.hypot(*(X[ls[:,0]]-X[ls[:,1]]).T); print('off ink by length',ln[c<=.62].sum()/ln.sum())
pickle.dump(dict(XY=XY,X=X,L=L,U0=U0,ins=ins,E=E,cov=dict(zip(map(tuple,ls.tolist()),c))),open('snap2.pkl','wb'))
