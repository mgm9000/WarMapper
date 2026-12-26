"""The network laid anew round the pinned corners."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'2_snap.py')).read().split("X=cycle(X,((18,3.)")[0]); t=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'2_snap.py')).read(); exec(t[t.index("def cover("):t.index("X=cycle(X,((18,3.)")])
import collections; from anchors import A
from scipy.interpolate import RBFInterpolator
q=pickle.load(open('snap2.pkl','rb')); X=q['X']; nb=collections.defaultdict(list)
for i,(a,b) in enumerate(ls): nb[a].append(i); nb[b].append(i)
c=cover(X); 
def badset(X):
    c=cover(X); c2=np.array([np.mean([c[j] for k in ls[i] for j in nb[k]]) for i in range(len(ls))]); return (c<=.62)|(c2<.55)
bad=badset(X); badn=np.zeros(N,bool); badn[ls[bad].ravel()]=True
ak=np.array(list(A)); av=np.array([A[k] for k in ak],float)
# zone round the anchors: every node within 130 px of one is laid anew, from the anchors and the good nodes outside
from scipy.spatial import cKDTree
d,_=cKDTree(U0[ak]).query(U0); zone=(d<150)&ins; good=ins&~zone&~badn; g=np.flatnonzero(good); g=g[np.random.default_rng(1).permutation(len(g))[:3500]]
f=RBFInterpolator(np.vstack([U0[ak],U0[g]])/1000,np.vstack([av-U0[ak],X[g]-U0[g]]),neighbors=24,kernel='linear')
X[zone]=U0[zone]+f(U0[zone]/1000); 
rest=badn&~zone&ins; 
if rest.any(): X[rest]=U0[rest]+f(U0[rest]/1000)
touched=zone|rest; lock=~(touched[ls[:,0]]|touched[ls[:,1]])
X=cycle(X,((12,1.),(12,.5),(8,.2),(6,.1)),lock=lock)
c=cover(X); ln=np.hypot(*(X[ls[:,0]]-X[ls[:,1]]).T); print('off ink by length',ln[c<=.62].sum()/ln.sum())
pickle.dump(dict(XY=XY,X=X,L=L,U0=U0,ins=ins,E=E,cov=dict(zip(map(tuple,ls.tolist()),c)),bad=dict(zip(map(tuple,ls.tolist()),badset(X)))),open('snap3.pkl','wb'))
