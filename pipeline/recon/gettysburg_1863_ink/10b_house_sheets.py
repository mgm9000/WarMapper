"""Sheets of cut-outs of the blocks, for the eye."""
import pickle,cv2,numpy as np
q=pickle.load(open('houses.pkl','rb')); G=cv2.imread('warren.jpg'); P,C,town=q['P'],q['C'],q['town']
def sheet(I,name,cols=21,sz=90):
    rows=[]
    for k in range(0,len(I),cols):
        row=[]
        for i in I[k:k+cols]:
            x,y=C[i].astype(int); s=G[y-19:y+19,x-19:x+19]; s=cv2.resize(s,(sz,sz),interpolation=cv2.INTER_CUBIC); cv2.rectangle(s,(0,0),(32,11),(255,255,255),-1); cv2.putText(s,str(i),(1,10),0,.38,(0,0,220),1,cv2.LINE_AA); row.append(cv2.copyMakeBorder(s,1,1,1,1,cv2.BORDER_CONSTANT))
        while len(row)<cols: row.append(np.full((sz+2,sz+2,3),200,np.uint8))
        rows.append(np.hstack(row))
    cv2.imwrite(name,np.vstack(rows))
A=np.flatnonzero((P>.5)&~town); A=A[np.argsort(-P[A])]; B=np.flatnonzero((P>.3)&(P<=.5)&~town); B=B[np.argsort(-P[B])]
print(len(A),len(B),np.searchsorted(-P[A],-.8)); np.save('hA.npy',A); np.save('hB.npy',B)
sheet(A[:420],'hA1.png'); sheet(A[420:],'hA2.png'); sheet(B,'hB.png')
