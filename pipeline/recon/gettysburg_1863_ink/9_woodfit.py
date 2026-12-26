"""How well each wood lies on Warren's trees, and the small further shift that suits it best."""
import cv2,numpy as np,pickle
from crop import *
from move import move
from shapely.geometry import Polygon,LineString
from others_poly import poly
D=np.load('D.npy').astype(np.float32); B=(D>.5).astype(np.float32)
# trees are blobs: ink that is neither long line nor empty paper. local ink density, contours thinned out by opening
T=cv2.GaussianBlur(B,(0,0),7); T=np.clip(T,0,.6)
OUT={}; rep=[]
def dn(p,s=20): l=LineString(p); return np.array([l.interpolate(t).coords[0] for t in np.arange(0,l.length,s)]+[p[-1]])
for r,parts in layer('raw','cover63'):
    if r['COVER']!='woods': continue
    P=[px(move(dn(p))) for p in parts if len(p)>3]; u=np.vstack(P)
    if (u[:,0].max()<470)|(u[:,0].min()>8470)|(u[:,1].min()>9380)|(u[:,1].max()<850): continue
    S=45; pad=S+26; x0,y0=(u.min(0)-pad).astype(int); x1,y1=(u.max(0)+pad).astype(int)
    M=np.zeros((y1-y0,x1-x0),np.uint8)
    cv2.fillPoly(M,[np.int32((p-[x0,y0])*8) for p in P],1,cv2.LINE_8,3); ring=cv2.dilate(M,np.ones((41,41),np.uint8))-cv2.dilate(M,np.ones((9,9),np.uint8)); 
    pat=np.zeros(M.shape,np.float32); X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(T.shape[1],x1),min(T.shape[0],y1); pat[Y0-y0:Y1-y0,X0-x0:X1-x0]=T[Y0:Y1,X0:X1]
    K=M/M.sum()-ring/max(1,ring.sum()); K=K[S:-S,S:-S].astype(np.float32)
    z=cv2.matchTemplate(pat,K,cv2.TM_CCORR); 
    if z.size==0: continue
    c=z.shape[0]//2; yy,xx=np.mgrid[-c:c+1,-(z.shape[1]//2):z.shape[1]//2+1][:, :z.shape[0],:z.shape[1]]; z2=z-.0009*np.hypot(xx,yy); j=np.unravel_index(z2.argmax(),z2.shape)
    a=M.sum()*1.21**2/1e4; ins=pat[M>0].mean()
    rep.append((r['RECNO'],round(a,2),round(float(ins),2),round(float(z[c,z.shape[1]//2]),3),round(float(z[j]),3),int(xx[j]),int(yy[j]),np.round((u.min(0)+u.max(0))/2).astype(int).tolist()))
pickle.dump(rep,open('woodrep.pkl','wb'))
print(len(rep)); g=[r for r in rep if r[4]-r[3]>.05 or r[3]<.08]; print(len(g)); [print(r) for r in sorted(g,key=lambda r:-r[1])]
s=np.array([[r[5],r[6]] for r in rep if r[1]>.5 and r[3]>.1]); print('best shift of the good ones px, median',np.median(np.hypot(*s.T)),'p90',np.percentile(np.hypot(*s.T),90))
