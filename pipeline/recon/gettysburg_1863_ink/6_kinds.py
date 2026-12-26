"""The classifier: worm, post and rail, stone, or no fence mark; then one kind along a fence. Labels of the second sheet of 130 strips are here."""
from cls import *
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.model_selection import GroupKFold
import cv2
P=pickle.load(open('pieces.pkl','rb')); i1=np.load('lab_idx.npy'); i2=np.load('lab_idx2.npy')
L2={k:'s' for k in range(70) if k not in (12,57)}; L2.update({k:'x' for k in (23,38,56,69)})
L2.update({int(a):b for a,b in re.findall(r'(\d+)([wpsx])',"70x71p72p73x74w75x76x78p79p80x81p82x83x84w85p86p87w88w90x91x93x94p95p97p99p100p101p102x103x104p105p106w107w110p111w112x113x114x115p116x117w118p119p120w121x122x123x124w126p127p128x129w")})
ALL={int(i1[k]):v for k,v in LAB.items()}; ALL.update({int(i2[k]):v for k,v in L2.items()}); print(Counter(ALL.values())); pickle.dump(ALL,open('labels.pkl','wb'))
idx=np.arange(len(P)); X,y,g=data(P,idx,ALL); mk=lambda:ExtraTreesClassifier(800,min_samples_leaf=2,class_weight='balanced',max_features=.3,random_state=0,n_jobs=2); out={}
for tr,te in GroupKFold(8).split(X,y,g):
    m=mk().fit(X[tr],y[tr]); pr=m.predict_proba(X[te])
    for k in set(g[te]): out[k]=pr[g[te]==k][:4].mean(0)
cl=m.classes_; r1=set(i1.tolist())
print('random set only, held out:',sorted(Counter((ALL[k],str(cl[p.argmax()])) for k,p in out.items() if k in r1).items()))
m=mk().fit(X,y); pr=np.mean([m.predict_proba(np.array([feats(J) for J in (z['I'] for z in P)]))],0); 
# along one fence: hidden kind w/p/s, x says only "not seen here"; the ends of a fence and the change of kind cost
K=['w','p','s']; ci={c:i for i,c in enumerate(cl)}; E=np.stack([pr[:,ci[k]] for k in K],1)*.9+.03; px=pr[:,ci['x']]
Lw=np.array([len(z['c']) for z in P]); em=np.log(E+px[:,None]*.33)*np.minimum(Lw,75)[:,None]/75
by={}
for i,z in enumerate(P): by.setdefault(z['line'],[]).append(i)
kind=np.empty(len(P),object); conf=np.zeros(len(P))
for li,I in by.items():
    A=np.log(np.array([[.94,.03,.03],[.03,.94,.03],[.03,.03,.94]])); n=len(I); e=em[I]; f=np.zeros((n,3)); b=np.zeros((n,3))
    f[0]=e[0]+np.log([.62,.28,.10])
    for t in range(1,n): f[t]=e[t]+np.logaddexp.reduce(f[t-1][:,None]+A,axis=0)
    for t in range(n-2,-1,-1): b[t]=np.logaddexp.reduce(A+(e[t+1]+b[t+1])[None],axis=1)
    p=f+b; p=np.exp(p-p.max(1,keepdims=True)); p/=p.sum(1,keepdims=True)
    for q,i in enumerate(I): kind[i]=K[p[q].argmax()]; conf[i]=p[q].max()
seen=1-px   # is there a fence mark under this piece at all?
fin=np.where((conf>.8)&((seen>.45)|(conf>.93)),kind,'?'); km=lambda m:round(Lw[m].sum()*1.21/1000)
print({k:(int((fin==k).sum()),km(fin==k)) for k in ('w','p','s','?')},'x-looking km',km(px>.6),'x-looking & given a kind',km((px>.6)&(fin!='?')))
pickle.dump(dict(fin=fin,conf=conf,px=px,pr=pr,cl=cl),open('kinds.pkl','wb'))
rng=np.random.default_rng(23); T=[i for i in rng.permutation(len(P)) if i not in ALL and Lw[i]>40][:130]; np.save('test_idx.npy',T)
rows=[]
for r in range(26):
    row=[]
    for q in range(5):
        z=P[T[r*5+q]]; im=np.clip(255-255*z['I'].T,0,255).astype(np.uint8)[:, :95]; im=cv2.copyMakeBorder(im,0,0,0,95-im.shape[1],cv2.BORDER_CONSTANT,value=200); im=cv2.resize(im,(380,75)); im=cv2.copyMakeBorder(im,2,2,34,2,cv2.BORDER_CONSTANT,value=230); cv2.putText(im,str(r*5+q),(1,24),0,.5,0,1,cv2.LINE_AA); row.append(im)
    rows.append(np.hstack(row))
cv2.imwrite('testA.png',np.vstack(rows[:13])); cv2.imwrite('testB.png',np.vstack(rows[13:]))
