"""Black blocks that may be houses, learnt from the 273 judged by eye for the sample square."""
import os
import re,cv2,numpy as np,pickle
from crop import *
from shapely.geometry import Polygon,box
src=open(os.path.join(HERE,'..','gettysburg_1863_sample.py')).read(); GOOD=eval(re.search(r'GOOD=(set\(\[.*?\]\))',src).group(1))
g=cv2.imread('warren.jpg',0)
def cand(x0,y0,x1,y1):
    q=(g[y0:y1,x0:x1]<95).astype(np.uint8); o=cv2.morphologyEx(q,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(8,8))); n,lab,st,cen=cv2.connectedComponentsWithStats(o); H=[]
    for i in range(1,n):
        a=st[i,4]
        if a<70 or a>1600: continue
        X,Y,w0,h0=st[i,:4]; sub=(lab[Y:Y+h0,X:X+w0]==i).astype(np.uint8); cn=max(cv2.findContours(sub,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)+[X,Y]; rc=cv2.minAreaRect(cn); w,h=rc[1]; w+=1; h+=1
        if min(w,h)<8 or a/(w*h)<.6 or max(w,h)/min(w,h)>3.4: continue
        H.append((rc,a,w,h,cv2.boxPoints(rc)+[x0,y0],cn+[x0,y0]))
    return H
SQ=box(*F.xy(39.825,-77.275),*F.xy(39.850,-77.235)); c=F.ground_to_warren([39.8505,39.8505,39.8245,39.8245],[-77.2755,-77.2345,-77.2345,-77.2755]); x0,y0=c.min(0).astype(int); x1,y1=c.max(0).astype(int)
S=[]
for h in cand(x0,y0,x1,y1):
    ll=F.warren_to_ground(h[4]); P=Polygon(F.xy(ll[:,0],ll[:,1]))
    if SQ.contains(P.centroid): S.append(h)
print('sample',len(S),len(GOOD))
def feat(h):
    rc,a,w,hh,bx,cn=h; c=np.array(bx).mean(0); r=np.linalg.norm(np.array(bx)-c,axis=1).max()+9; X,Y=(c-r).astype(int); n=int(2*r)+1
    s=g[max(0,Y):Y+n,max(0,X):X+n]; m=np.zeros(s.shape,np.uint8); cv2.fillPoly(m,[np.int32(bx-[max(0,X),max(0,Y)])],1); 
    if m.sum()<5: return np.zeros(14)
    d1=cv2.dilate(m,np.ones((3,3),np.uint8)); d2=cv2.dilate(m,np.ones((9,9),np.uint8)); d3=cv2.dilate(m,np.ones((17,17),np.uint8)); r1=(d2-d1)>0; r2=(d3-d2)>0; e=cv2.erode(m,np.ones((3,3),np.uint8))>0
    e=e if e.sum() else m>0
    return np.array([a,w*hh,a/(w*hh),max(w,hh)/min(w,hh),min(w,hh),max(w,hh),s[e].mean(),s[e].std(),np.percentile(s[e],90),(s[r1]<120).mean(),(s[r2]<120).mean(),s[r1].mean(),cv2.contourArea(cv2.convexHull(cn))/max(1,a),cv2.arcLength(cn,True)/np.sqrt(a)])
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.model_selection import cross_val_predict
X=np.array([feat(h) for h in S]); y=np.array([i in GOOD for i in range(len(S))]); mk=lambda:ExtraTreesClassifier(800,min_samples_leaf=2,class_weight='balanced',random_state=0,n_jobs=2)
p=cross_val_predict(mk(),X,y,cv=8,method='predict_proba')[:,1]; print('held out: right',((p>.5)==y).mean(),'missed',((p<=.5)&y).sum(),'false',((p>.5)&~y).sum())
m=mk().fit(X,y); H=cand(455,845,8480,9385); P=m.predict_proba(np.array([feat(h) for h in H]))[:,1]; C=np.array([np.array(h[4]).mean(0) for h in H])
G2=np.array([F.xy(*F.warren_to_ground(np.array(h[4])).T) for h in H]); T=(G2.mean(1)); town=(T[:,0]>-520)&(T[:,0]<700)&(T[:,1]>-800)&(T[:,1]<620)
print(len(H),'blocks; likely houses',(P>.5).sum(),'in town',((P>.5)&town).sum(),'out',((P>.5)&~town).sum(),'unsure out',((P>.2)&(P<=.5)&~town).sum())
pickle.dump(dict(H=[(h[4],h[1]) for h in H],P=P,C=C,G=G2,town=town),open('houses.pkl','wb'))
def sheet(I,name,cols=26,sz=70):
    rows=[]; 
    for k in range(0,len(I),cols):
        row=[]
        for i in I[k:k+cols]:
            x,y=C[i].astype(int); s=G[y-22:y+22,x-22:x+22]; s=cv2.resize(s,(sz,sz),interpolation=cv2.INTER_CUBIC) if s.shape[:2]==(44,44) else np.zeros((sz,sz,3),np.uint8); cv2.putText(s,str(i),(1,10),0,.36,(0,0,220),1,cv2.LINE_AA); row.append(cv2.copyMakeBorder(s,1,1,1,1,cv2.BORDER_CONSTANT))
        while len(row)<cols: row.append(np.zeros((sz+2,sz+2,3),np.uint8))
        rows.append(np.hstack(row))
    cv2.imwrite(name,np.vstack(rows))
sheet(np.flatnonzero((P>.2)&~town),'hs_out.png')
