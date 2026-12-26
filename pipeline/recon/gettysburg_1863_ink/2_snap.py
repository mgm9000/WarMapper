"""Slide the park's fence network on to Warren's ink: every node may move, neighbours move alike."""
import os
import sys,pickle; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','georef'))
import cv2,numpy as np,gettysburg_warren_fits as F,scipy.sparse as sp
from scipy.sparse.linalg import spsolve
from scipy.interpolate import RegularGridInterpolator as RI
from gettysburg_unit_shift import layer
D=np.load('D.npy').astype(np.float32)
q=pickle.load(open('field.pkl','rb')); s1,s2=[RI(a[:2],a[2],bounds_error=False,fill_value=None) for a in (q['G1'],q['G2'])]
def total(u): a=s1(u); return a+s2(u+a)
def topx(P): ll=F.latlon(P); return F.ground_to_warren(ll[:,0],ll[:,1])
FL=[(r['RECNO'],p) for r,ps in layer('raw','fenall63') for p in ps if len(p)>1]
# nodes: vertices merged within 2 m, and points put in every 45 m or less
key={}; XY=[]; L=[]
def node(p):
    k=(round(p[0]/2),round(p[1]/2))
    for a in (0,1,-1):
        for b in (0,1,-1):
            if (k[0]+a,k[1]+b) in key and np.hypot(*(XY[key[(k[0]+a,k[1]+b)]]-p))<2.5: return key[(k[0]+a,k[1]+b)]
    key[k]=len(XY); XY.append(np.array(p)); return key[k]
for rec,p in FL:
    o=[node(p[0])]
    for a,b in zip(p,p[1:]):
        n=max(1,int(np.ceil(np.hypot(*(b-a))/45)))
        for i in range(1,n+1):
            k=node(a+(b-a)*i/n)
            if k!=o[-1]: o.append(k)
    if len(o)>1: L.append((rec,o))
XY=np.array(XY); U0=topx(XY); ins=(U0[:,0]>455)&(U0[:,0]<8480)&(U0[:,1]>840)&(U0[:,1]<9390); print(len(XY),'nodes',ins.sum(),'on sheet',len(L))
N=len(XY); X=U0+total(U0); E=sorted({(min(a,b),max(a,b)) for _,o in L for a,b in zip(o,o[1:])}); E=np.array(E)
K=cv2.GaussianBlur(np.minimum(D,1)**1.3,(0,0),1.5)
# T junctions: a node lying on another fence's edge is tied to it
from shapely import STRtree; from shapely.geometry import LineString,Point
tr=STRtree([LineString(XY[[a,b]]) for a,b in E]); ties=[]
for i in range(N):
    for j in tr.query(Point(XY[i]).buffer(4)):
        a,b=E[j]
        if i in (a,b): continue
        l=LineString(XY[[a,b]]); 
        if l.distance(Point(XY[i]))<4: t=l.project(Point(XY[i]))/l.length; ties.append((i,a,b,t))
print(len(ties),'T ties')
def render(X):
    R=np.zeros(D.shape,np.uint8)
    for a,b in E: 
        if ins[a] or ins[b]: cv2.line(R,tuple(np.int32(X[a]*8)),tuple(np.int32(X[b]*8)),255,2,cv2.LINE_AA,3)
    return cv2.GaussianBlur(R.astype(np.float32)/255,(0,0),1.5)
ls=np.array([(a,b) for a,b in E if ins[a] and ins[b]])
def measure(X,S,ext=30,ctx=22):
    R=render(X); A,B=X[ls[:,0]],X[ls[:,1]]; d=B-A; ln=np.hypot(*d.T)+1e-6; T=d/ln[:,None]; Nn=np.c_[-T[:,1],T[:,0]]; M=(A+B)/2
    off=np.zeros(len(ls)); w=np.zeros(len(ls)); ds=np.arange(-S,S+1)
    for i in range(len(ls)):
        h=ln[i]/2+ext; t=np.arange(-h,h+.1,1.5); v=np.arange(-S-ctx,S+ctx+1)
        mx=(M[i,0]+t[:,None]*T[i,0]+v[None]*Nn[i,0]).astype(np.float32); my=(M[i,1]+t[:,None]*T[i,1]+v[None]*Nn[i,1]).astype(np.float32)
        k=cv2.remap(K,mx,my,cv2.INTER_LINEAR); r=cv2.remap(R,mx[:,S:-S],my[:,S:-S],cv2.INTER_LINEAR)
        g=np.exp(-(np.arange(-ctx,ctx+1)/14.)**2)*1.; r0=(r-r.mean())*g; nr=np.sqrt((r0**2).sum())+1e-6
        sc=cv2.matchTemplate(k,r0.astype(np.float32),cv2.TM_CCORR)[0]
        kk=np.array([np.sqrt(((k[:,j:j+2*ctx+1]-k[:,j:j+2*ctx+1].mean())**2*g).sum()) for j in range(2*S+1)])+1e-6
        sc=sc/nr/kk-.0012*np.abs(ds)
        j=int(sc.argmax()); z=sc.copy(); z[max(0,j-5):j+6]=-1; m=sc[j]-max(z.max(),0); off[i]=ds[j]; w[i]=max(0,sc[j]-.12)*min(1,max(0,m)/.08)
    return off,w,Nn,ln
def cycle(X,plan,lock=None):
  prior=X.copy()
  global K
  for it,(S,lam) in enumerate(plan):
      off,w,Nn,ln=measure(X,S); V=X-prior
      if lock is not None: off=np.where(lock,0,off); w=np.where(lock,1.5,w)
      rob=np.ones(len(ls))
      for k in range(6):
          rows=[];cols=[];val=[];rhs=[];r=0
          W=np.sqrt(w*rob*np.minimum(ln,45)/30)
          a,b=ls.T
          for ax in (0,1): 
              rows+= [np.arange(len(ls))]*2; cols+=[a*2+ax,b*2+ax]; val+=[W*Nn[:,ax]*.5]*2
          rhs.append(W*(off+((V[a]+V[b])/2*Nn).sum(1))); r=len(ls)
          le=np.hypot(*(prior[E[:,0]]-prior[E[:,1]]).T); sm=np.sqrt(lam*.12*30/np.maximum(le,8))
          for ax in (0,1): rows+=[r+np.arange(len(E))]*2; cols+=[E[:,0]*2+ax,E[:,1]*2+ax]; val+=[sm,-sm]; rhs.append(np.zeros(len(E))); r+=len(E)
          if ties:
              tI=np.array([t[:3] for t in ties]); tt=np.array([t[3] for t in ties])
              for ax in (0,1): rows+=[r+np.arange(len(ties))]*3; cols+=[tI[:,0]*2+ax,tI[:,1]*2+ax,tI[:,2]*2+ax]; val+=[np.ones(len(ties)),-(1-tt),-tt]; rhs.append(np.zeros(len(ties))); r+=len(ties)
          rows+=[r+np.arange(2*N)]; cols+=[np.arange(2*N)]; val+=[np.full(2*N,.02)]; rhs.append(np.zeros(2*N)); r+=2*N
          M=sp.csr_matrix((np.concatenate(val),(np.concatenate(rows),np.concatenate(cols))),shape=(r,2*N)); v=spsolve((M.T@M).tocsc(),M.T@np.concatenate(rhs)).reshape(-1,2)
          res=((v[a]+v[b])/2*Nn).sum(1)-(off+((V[a]+V[b])/2*Nn).sum(1)); rob=1/(1+(res/4)**2)**2
      X=prior+v; good=w>.05; print(it,'S',S,'good %.2f'%good.mean(),'|off| med %.1f p90 %.1f'%(np.median(abs(off[good])),np.percentile(abs(off[good]),90)),'left med %.1f p90 %.1f'%(np.median(abs(res[good])),np.percentile(abs(res[good]),90)))
  return X

def cover(X,rad=3):
    """share of each piece with fence-dark ink within rad px, and mean darkness"""
    M=cv2.dilate((D>.5).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*rad+1,2*rad+1))); c=np.zeros(len(ls)); 
    for i,(a,b) in enumerate(ls):
        n=max(4,int(np.hypot(*(X[b]-X[a])))); p=X[a]+(X[b]-X[a])*np.linspace(0,1,n)[:,None]; q=np.int32(np.round(p)); c[i]=M[np.clip(q[:,1],0,M.shape[0]-1),np.clip(q[:,0],0,M.shape[1]-1)].mean()
    return c
X=cycle(X,((18,3.),(14,1.5),(10,.6),(8,.3),(6,.2)))
K_full=K.copy()
for rd in range(2):
    c=cover(X); on=c>.62; print('round',rd,'on ink %.3f'%on.mean())
    R=np.zeros(D.shape,np.uint8)
    for i in np.flatnonzero(on): a,b=ls[i]; cv2.line(R,tuple(np.int32(X[a]*8)),tuple(np.int32(X[b]*8)),1,9,cv2.LINE_8,3)
    K=cv2.GaussianBlur(np.where(R>0,0,np.minimum(D,1)**1.3).astype(np.float32),(0,0),1.5)
    E_all=E; E=E[~np.isin(np.arange(len(E)),[])]
    _r=render
    def render(X,_off=ls[~on]):
        R=np.zeros(D.shape,np.uint8)
        for a,b in _off: cv2.line(R,tuple(np.int32(X[a]*8)),tuple(np.int32(X[b]*8)),255,2,cv2.LINE_AA,3)
        return cv2.GaussianBlur(R.astype(np.float32)/255,(0,0),1.5)
    X=cycle(X,((26,1.),(16,.5),(10,.3),(6,.2)),lock=on)
    render=_r
K=K_full
c=cover(X); print('final on ink %.3f'%(c>.62).mean())
cov=dict(zip(map(tuple,ls.tolist()),c))
pickle.dump(dict(XY=XY,X=X,L=L,U0=U0,ins=ins,E=E,cov=cov),open('snap.pkl','wb'))
t=(X-U0)[ins]; print('move px med',np.median(np.hypot(*t.T)).round(1),'p90',np.percentile(np.hypot(*t.T),90).round(1))
