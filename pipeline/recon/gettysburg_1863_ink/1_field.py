"""Displacement park -> Warren's ink over the whole sheet; per-fence refinement."""
import os
import sys,pickle; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','georef'))
import cv2,numpy as np,gettysburg_warren_fits as F
from gettysburg_unit_shift import layer
from scipy.interpolate import RBFInterpolator,RegularGridInterpolator
from shapely.geometry import LineString
g=cv2.imread('warren.jpg',0); bg=cv2.medianBlur(cv2.resize(g,None,fx=.25,fy=.25),41); bg=cv2.resize(bg,(g.shape[1],g.shape[0])); D=np.clip((bg.astype(np.float32)-g)/90,0,1); np.save('D.npy',D.astype(np.float16))
def topx(P): ll=F.latlon(P); return F.ground_to_warren(ll[:,0],ll[:,1])
def dens(p,s=20):
    l=LineString(p); n=max(1,int(l.length//s)); return np.array([l.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,n+1)])
FL=[(r['RECNO'],p) for r,ps in layer('raw','fenall63') for p in ps if len(p)>1]
allp=[dens(p) for _,p in FL]; n=np.cumsum([0]+[len(a) for a in allp]); Z=topx(np.vstack(allp)); PX=[Z[a:b] for a,b in zip(n,n[1:])]
IN=lambda u:(u[:,0]>470)&(u[:,0]<8470)&(u[:,1]>850)&(u[:,1]<9380)
keep=[i for i,u in enumerate(PX) if IN(u).mean()>.5]; print(len(FL),'fences',len(keep),'on the sheet')
B0=np.array([450,840]); B1=np.array([8480,9390])
# the sheet is hard to follow in woods: heavy strokes only
K0=cv2.GaussianBlur(D,(0,0),1.6)
def field(px,B,S,shift=None,mins=.16):
    R=np.zeros(D.shape,np.uint8)
    for u in px: cv2.polylines(R,[np.int32((u+(0 if shift is None else shift(u)))*8)],False,255,2,cv2.LINE_AA,3)
    R=cv2.GaussianBlur(R.astype(np.float32),(0,0),1.6); out=[]
    for y in range(B0[1],B1[1]-B//2,B//2):
        for x in range(B0[0],B1[0]-B//2,B//2):
            t=R[y:y+B,x:x+B]
            if t.max()<50 or (t>60).mean()<.006: continue
            q=cv2.matchTemplate(K0[y-S:y+B+S,x-S:x+B+S],t,cv2.TM_CCOEFF_NORMED); _,m,_,l=cv2.minMaxLoc(q); z=q.copy(); cv2.circle(z,l,10,-1,-1)
            if m>mins and m-z.max()>.03: out.append((x+B/2,y+B/2,l[0]-S,l[1]-S,m))
    return np.array(out)
def smooth(o,s):
    C=o[:,:2]; V=o[:,2:4].copy(); w=np.ones(len(o),bool)
    for _ in range(5):
        f=RBFInterpolator(C[w]/1000,V[w],kernel='thin_plate_spline',smoothing=s,degree=1); r=np.hypot(*(f(C/1000)-V).T); w=r<max(7,2.5*np.median(r))
    X=np.arange(300,8700,120.); Y=np.arange(700,9600,120.); XX,YY=np.meshgrid(X,Y,indexing='ij'); g=f(np.c_[XX.ravel(),YY.ravel()]/1000).reshape(len(X),len(Y),2); h=RegularGridInterpolator((X,Y),g,bounds_error=False,fill_value=None)
    return h,w,r,(X,Y,g)
o=field([PX[i] for i in keep],420,34); s1,w,r,G1=smooth(o,1.); print(len(o),w.sum(),'median',np.median(o[w][:,2:4],0),'sd',o[w][:,2:4].std(0).round(1),'resid',np.median(r[w]).round(1))
o2=field([PX[i] for i in keep],300,16,s1); s2,w2,r2,G2=smooth(o2,.5); print(len(o2),w2.sum(),np.median(o2[w2][:,2:4],0),'resid',np.median(r2[w2]).round(1),np.percentile(r2,90).round(1))
u=Z[IN(Z)]; a=s1(u); t=a+s2(u+a); print('total shift px: median vec',np.median(t,0).round(1),'median len',np.median(np.hypot(*t.T)).round(1),'p90',np.percentile(np.hypot(*t.T),90).round(1),' (1px=1.21 m)')
for nm,m in (('NW',(u[:,0]<4000)&(u[:,1]<3700)),('N',(u[:,0]>4000)&(u[:,0]<6500)&(u[:,1]<3700)),('NE',(u[:,0]>6500)&(u[:,1]<3700)),('SW',(u[:,0]<4000)&(u[:,1]>5000)),('S',(u[:,0]>4000)&(u[:,0]<6500)&(u[:,1]>5000)),('SE',(u[:,0]>6500)&(u[:,1]>5000))): print(nm,np.median(t[m],0).round(1),np.std(t[m],0).round(1))
pickle.dump(dict(G1=G1,G2=G2),open('field.pkl','wb'))
