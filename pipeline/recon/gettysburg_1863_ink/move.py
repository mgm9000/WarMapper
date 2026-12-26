"""How far to move any point of the park's layers, from the fences about it."""
import os
import pickle,numpy as np,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','georef'))
import gettysburg_warren_fits as F
from scipy.spatial import cKDTree
q=pickle.load(open('snap3.pkl','rb')); b=np.zeros(len(q['XY']),int); g=np.zeros(len(q['XY']),int)
for k,v in q['bad'].items():
    for n in k: b[n]+=v; g[n]+=not v
gd=np.flatnonzero((g>0)&(b==0)); W=F.xy(*F.warren_to_ground(q['X'][gd]).T); A=q['XY'][gd]; D=W-A
T=cKDTree(A)
def field(P,k=24,s=60.):
    """how far Warren's lines lie from the park's here: the fences about, near ones first, luck voted out"""
    P=np.atleast_2d(P); d,i=T.query(P,k=k); w=1/(d+s)**2; v=D[i]; m=np.median(v,1); 
    for _ in range(4): r=np.hypot(*(v-m[:,None]).transpose(2,0,1)); ww=w/(1+(r/12)**2); m=(v*ww[...,None]).sum(1)/ww.sum(1)[:,None]
    return m,d[:,0]
def move(P): return np.asarray(P,float)+field(P)[0]
if __name__=='__main__':
    print(len(gd),'shift m median',np.median(np.hypot(*D.T)).round(1),'p90',np.percentile(np.hypot(*D.T),90).round(1))
