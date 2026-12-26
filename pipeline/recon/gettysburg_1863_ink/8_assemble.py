"""Pieces joined to fences; what no line of Warren's answers to is left off."""
import pickle,numpy as np
from collections import Counter,defaultdict
P=pickle.load(open('pieces.pkl','rb')); K=pickle.load(open('kinds.pkl','rb')); fin=K['fin'].copy(); px=K['px']; conf=K['conf']
by=defaultdict(list)
for i,z in enumerate(P): by[z['line']].append(i)
n=len(P); L=np.array([len(z['c']) for z in P]); out=[]; dropped=0; C=Counter()
for li,I in by.items():
    seen=np.array([px[i]<.5 for i in I])
    for q,i in enumerate(I):          # nothing of a fence under this piece: it takes a kind only between two pieces of that kind
        if px[i]>.6 and fin[i]!='?':
            a=[fin[I[j]] for j in range(max(0,q-2),q) if px[I[j]]<.5]; b=[fin[I[j]] for j in range(q+1,min(len(I),q+3)) if px[I[j]]<.5]
            if not(a and b and a[-1]==b[0]==fin[i]): fin[i]='?'
    if (L[I]*seen).sum()<.34*L[I].sum(): dropped+=L[I].sum(); continue
    # a long run with nothing under it at either end or in the middle is left off
    keep=np.ones(len(I),bool); r=0
    while r<len(I):
        if not seen[r]:
            e=r
            while e<len(I) and not seen[e]: e+=1
            if L[I[r:e]].sum()>190: keep[r:e]=False; dropped+=L[I[r:e]].sum()
            r=e
        else: r+=1
    cur=None
    for q,i in enumerate(I):
        if not keep[q]: cur=None; continue
        p=P[i]['pts']; k=fin[i]; join=cur is not None and np.hypot(*(cur[1][-1][-1]-p[0]))<3
        if join and cur[0]==k: cur[1].append(p)
        else:
            if join: p=np.vstack([cur[1][-1][-1:],p])
            cur=[k,[p]]; out.append(cur)
F=[(k,np.vstack(ps)) for k,ps in out]; 
for k,p in F: C[k]+=np.hypot(*np.diff(p,axis=0).T).sum()*1.21/1000
print({k:round(v) for k,v in C.items()},'km; left off',round(dropped*1.21/1000),'km'); pickle.dump(F,open('fences.pkl','wb'))
