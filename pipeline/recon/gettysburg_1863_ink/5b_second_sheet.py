"""The first try of the classifier, and the second sheet of 130 strips it asks to have labelled: stone walls, and the ones it is least sure of."""
from cls import *
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.model_selection import GroupKFold
P=pickle.load(open('pieces.pkl','rb')); idx=np.load('lab_idx.npy'); print(Counter(LAB.values()))
X,y,g=data(P,idx,LAB); mk=lambda:ExtraTreesClassifier(600,min_samples_leaf=2,class_weight='balanced',max_features=.3,random_state=0,n_jobs=2)
out={}
for tr,te in GroupKFold(8).split(X,y,g):
    m=mk().fit(X[tr],y[tr]); pr=m.predict_proba(X[te])
    for k in set(g[te]): out[k]=pr[g[te]==k][:4].mean(0)
cl=m.classes_; print(cl)
for th in (0,.5,.6,.7):
    C=Counter()
    for k,p in out.items(): C[(LAB[k],cl[p.argmax()] if p.max()>=th else '?')]+=1
    print(th,sorted(C.items()))
m=mk().fit(X,y); F=np.array([feats(z['I']) for z in P]); pr=m.predict_proba(F); np.save('proba0.npy',pr)
print(Counter(cl[pr.argmax(1)]))
import cv2
rng=np.random.default_rng(11); used=set(idx.tolist()); c=cl[pr.argmax(1)]; s=np.sort(pr,1); mar=s[:,-1]-s[:,-2]
A=[i for i in rng.permutation(np.flatnonzero(c=='s')) if i not in used and len(P[i]['c'])>35][:70]; B=[i for i in np.argsort(mar) if i not in used and i not in A and len(P[i]['c'])>40]; B=list(rng.permutation(B[:600])[:60])
idx2=np.array(A+B); np.save('lab_idx2.npy',idx2)
rows=[]
for r in range(26):
    row=[]
    for q in range(5):
        k=r*5+q; z=P[idx2[k]]; im=np.clip(255-255*z['I'].T,0,255).astype(np.uint8)[:, :95]; im=cv2.copyMakeBorder(im,0,0,0,95-im.shape[1],cv2.BORDER_CONSTANT,value=200); im=cv2.resize(im,(380,75)); im=cv2.copyMakeBorder(im,2,2,34,2,cv2.BORDER_CONSTANT,value=230); cv2.putText(im,str(k),(1,24),0,.5,0,1,cv2.LINE_AA); row.append(im)
    rows.append(np.hstack(row))
cv2.imwrite('labA.png',np.vstack(rows[:14])); cv2.imwrite('labB.png',np.vstack(rows[14:]))
