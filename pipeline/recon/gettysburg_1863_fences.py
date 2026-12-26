"""What kind each fence was, read off Warren's marks by program (25 Dec 2026): worm (a wavy line), post and rail (dashes and dots), stone (close dots). For the sample square only.

  python3 pipeline/recon/gettysburg_1863_fences.py <warren.jpg> <folder of the park's layers> <kinds.pkl>

The lines are the park's (fenall63), corrected; they still lie up to about 20 m from Warren's, so they are first slid on to his ink, block by block. Then each 90 m or so is followed on the scan and its gaps counted.
Checked by eye on 48 pieces taken at random: 30 right, 7 wrong, 11 where no fence could be made out by eye at that place. Good enough to judge the look; not yet good enough to publish.
"""
import os, pickle, sys
from collections import Counter
import cv2, numpy as np, shapefile
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import gaussian_filter1d, map_coordinates
from shapely.geometry import LineString, box
from shapely.ops import substring
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'georef'))
import gettysburg_warren_fits as F
from gettysburg_unit_shift import layer as park_layer

SCAN, PARK, OUT = sys.argv[1:4]
def layer(n): return park_layer(PARK, n)
SQ=box(*F.xy(39.825,-77.275),*F.xy(39.850,-77.235)).buffer(30)
g=cv2.imread(SCAN,0); bg=cv2.medianBlur(cv2.resize(g,None,fx=.25,fy=.25),41); bg=cv2.resize(bg,(g.shape[1],g.shape[0])); D=np.clip((bg.astype(np.float32)-g)/90,0,1)
def topx(P): ll=F.latlon(P); return F.ground_to_warren(ll[:,0],ll[:,1])
def dens(p,s=20):
    l=LineString(p); n=max(1,int(l.length//s)); return np.array([l.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,n+1)])
B0=np.array([1492,1618]); B1=np.array([5021,4514])
def field(lines_px,B=420,S=34,shift=None,mins=.16):
    R=np.zeros(D.shape,np.uint8)
    for u in lines_px: cv2.polylines(R,[np.int32((u+(0 if shift is None else shift(u)))*8)],False,255,2,cv2.LINE_AA,3)
    R=cv2.GaussianBlur(R.astype(np.float32),(0,0),1.6); K=cv2.GaussianBlur(D,(0,0),1.6); out=[]
    for y in range(B0[1]-100,B1[1],B//2):
        for x in range(B0[0]-100,B1[0],B//2):
            t=R[y:y+B,x:x+B]
            if t.max()<50 or (t>60).mean()<.008: continue
            q=cv2.matchTemplate(K[y-S:y+B+S,x-S:x+B+S],t,cv2.TM_CCOEFF_NORMED); _,m,_,l=cv2.minMaxLoc(q); z=q.copy(); cv2.circle(z,l,10,-1,-1)
            if m>mins and m-z.max()>.03: out.append((x+B/2,y+B/2,l[0]-S,l[1]-S,m))
    return np.array(out)
def smooth(o,s=.6):
    C=o[:,:2]; V=o[:,2:4].copy(); w=np.ones(len(o),bool)
    for _ in range(4):
        f=RBFInterpolator(C[w]/1000,V[w],kernel='thin_plate_spline',smoothing=s,degree=1); r=np.hypot(*(f(C/1000)-V).T); w=r<max(9,2.5*np.median(r))
    return (lambda u:f(np.atleast_2d(u)/1000)),w,r
FL=[(r['RECNO'],p) for r,ps in layer('fenall63') for p in ps if len(p)>1 and LineString(p).intersects(SQ)]
PX=[topx(dens(p)) for _,p in FL]
o=field(PX); s1,w,r=smooth(o); print(len(o),w.sum(),'median shift px',np.median(o[w][:,2:4],0),'spread',np.std(o[w][:,2:4],0).round(1),'resid',np.median(r[w]).round(1))
o2=field(PX,B=300,S=18,shift=s1); s2,w2,r2=smooth(o2,.4); print(len(o2),w2.sum(),np.median(o2[w2][:,2:4],0),np.median(r2[w2]).round(1))
def total(u): a=s1(u); return a+s2(u+a)
def classify2(s,Wd=9):
    P=dens(s.coords,1.0); U=topx(P[::12] if len(P)>13 else P); t=np.linspace(0,1,len(P)); tc=t[::12] if len(P)>13 else t; U=np.c_[np.interp(t,tc,U[:,0]),np.interp(t,tc,U[:,1])]; U=U+total(U)
    n=len(U); T=np.gradient(gaussian_filter1d(U,6,axis=0,mode='nearest'),axis=0); T/=np.hypot(*T.T)[:,None]+1e-9; N=np.c_[-T[:,1],T[:,0]]
    ds=np.arange(-Wd,Wd+.1,.5); Q=U[:,None]+ds[None,:,None]*N[:,None]; I=map_coordinates(D,[Q[...,1],Q[...,0]],order=1,mode='nearest')
    J=gaussian_filter1d(gaussian_filter1d(I,8,axis=0,mode='nearest'),2,axis=1)-.004*np.abs(ds); S=J.copy(); B=np.zeros(J.shape,int)
    for i in range(1,len(J)):
        c=np.stack([np.r_[-9,S[i-1,:-1]]-.05,S[i-1],np.r_[S[i-1,1:],-9]-.05]); k=c.argmax(0); S[i]+=c.max(0); B[i]=k-1
    j=int(S[-1].argmax()); path=[j]
    for i in range(len(J)-1,0,-1): j=j+B[i,j]; path.append(j)
    path=np.array(path[::-1]); on=np.array([I[i,max(0,p-6):p+7].max() for i,p in enumerate(path)])>.45
    ed=np.flatnonzero(np.diff(np.r_[0,on.astype(int),0])); runs=ed[1::2]-ed[::2]; gaps=max(0,len(runs)-1)/n*100; mr=float(np.median(runs)) if len(runs) else 0; cov=float(on.mean())
    pos=np.array([(I[i]**2*(np.abs(np.arange(len(ds))-p)<=6)*ds).sum()/((I[i]**2*(np.abs(np.arange(len(ds))-p)<=6)).sum()+1e-6) for i,p in enumerate(path)]); hp=pos-gaussian_filter1d(pos,5); wob=float(hp[on].std()) if on.sum()>5 else 0
    q=dict(cov=round(cov,2),gaps=round(gaps,1),run=mr,wob=round(wob,2),n=n)
    k='none' if cov<.45 else 'stone' if gaps>12 and mr<6 else 'post' if gaps>=1.9 and mr<36 and cov<.93 else 'worm' if cov>.88 else '?'
    return k,q,U+N*ds[path][:,None]
if __name__ == '__main__':
    out=[]
    for rec,p in FL:
        c=LineString(p).intersection(SQ)
        for l in getattr(c,'geoms',[c]):
            if l.geom_type!='LineString' or l.length<8: continue
            m=max(1,round(l.length/90)); parts=[substring(l,i/m,(i+1)/m,normalized=True) for i in range(m)]; R=[classify2(s) for s in parts]
            # one kind to a run: the longest vote wins along the whole fence between its ends, unless a stretch of 2+ pieces disagrees
            ks=[r[0] for r in R]; raw=list(ks)
            for i in range(m):
                v=Counter()
                for j in range(max(0,i-2),min(m,i+3)):
                    if raw[j] in('worm','post','stone'): v[raw[j]]+=(3 if j==i else 1)*(1.6 if R[j][1]['gaps']==0 and R[j][1]['run']>60 else 1)
                if v: ks[i]=v.most_common(1)[0][0]
            out+= [(rec,s,k,r[1],r[2]) for s,k,r in zip(parts,ks,R)]
    print(len(out)); L=Counter()
    for o in out: L[o[2]]+=o[1].length
    print({k:round(v) for k,v in L.items()}); pickle.dump(out,open(OUT,'wb'))
