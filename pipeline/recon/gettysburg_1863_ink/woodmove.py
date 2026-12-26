"""A park polygon moved on to Warren's sheet."""
import os
import pickle,numpy as np
import sys; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','georef'))
from move import move,F
from others_poly import poly
rep={r[0]:r for r in pickle.load(open('woodrep.pkl','rb'))}
def px(P): ll=F.latlon(P); return F.ground_to_warren(ll[:,0],ll[:,1])
def gr(u): return F.xy(*F.warren_to_ground(u).T)
def dens(p,s=25):
    o=[p[0]]
    for a,b in zip(p,p[1:]):
        n=max(1,int(np.ceil(np.hypot(*(b-a))/s))); o+=[a+(b-a)*i/n for i in range(1,n+1)]
    return np.array(o)
def nudge(rec):
    r=rep.get(rec)
    if r is None: return None,0
    ok=r[1]>=.8 and r[4]>=.17 and r[4]-r[3]>.045
    return (np.array([r[5],r[6]]) if ok else np.zeros(2)), (r[4] if ok else r[3])
def moved(rec,parts,extra=True):
    P=[move(dens(np.asarray(p))) for p in parts if len(p)>2]
    d,score=nudge(rec) if extra else (None,None)
    if d is not None and np.any(d): P=[gr(px(p)+d) for p in P]
    return poly(P),score,(d is not None and bool(np.any(d)))
