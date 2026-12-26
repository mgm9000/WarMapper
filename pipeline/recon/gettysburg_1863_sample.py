"""The Gettysburg 1863 sample square (Herr Ridge, Willoughby Run, McPherson Ridge), for a test page only (25 Dec 2026, claude/gettysburg-recon-prompts.md, Prompt 1). It is not on the site.

  python3 pipeline/recon/gettysburg_1863_sample.py <warren.jpg> <folder of the park's layers> <kinds.pkl from gettysburg_1863_fences.py> <out.geojson>

Woods, orchards, trees, fences and runs from the park's 1863 layers; roads and the railroad bed on today's lines, which lie on Warren's; houses off his scan. S901 and S902 stand for Warren and the park until Prompt 2 gives them ids.
"""
import json, math, os, pickle, sys
from collections import Counter
import cv2, numpy as np
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box
from shapely.ops import linemerge, unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [HERE, os.path.join(ROOT, 'pipeline', 'georef')]
import gettysburg_warren_fits as F
from gettysburg_unit_shift import layer as park_layer
from gettysburg_1863_marks import *

SCAN, PARK, KINDS, OUTF = sys.argv[1:5]
SHEET=[-77.275,39.825,-77.235,39.850]; BX=box(*F.xy(SHEET[1],SHEET[0]),*F.xy(SHEET[3],SHEET[2]))
DAY='1863-07-01'; OUT=[]
def LL(P): q=F.latlon(np.asarray(P)); return [[round(float(b),6),round(float(a),6)] for a,b in q]
def feat(fid,layer,kind,desc,geom,coords,src,method,conf,prec,basis,**k): OUT.append(dict(type='Feature',properties={**dict(id=fid,layer=layer,kind=kind,desc=desc,source_id=src,method=method,confidence=conf,precision_m=prec,basis=basis,review='Needs review'),'from':DAY,'to':'1863-07-03',**k},geometry=dict(type=geom,coordinates=coords)))
def layer(n): return park_layer(PARK, n)
def lines(g): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='LineString' and q.length>1]
def polys(g): return [q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon']
rng=np.random.default_rng(1863); cnt=Counter()
PK='The Park Service\'s 1863 layer, off its old grid and corrected onto today\'s roads (3.5 m at the median, 17 m at the 90th percentile).'
# woods, orchards, trees
for r,parts in layer('cover63'):
    if len(parts[0])<4: continue
    g=Polygon(parts[0],[p for p in parts[1:] if len(p)>3 and Polygon(parts[0]).buffer(0).contains(Point(p[0]))]).buffer(0).intersection(BX)
    for i,p in enumerate(polys(g)):
        if p.area<60: continue
        if r['COVER']=='woods': m,k=woodmarks(p,rng); lay='woods'
        elif r['COVER']=='orch': m,k=orchmarks(p,rng); lay='orchards'
        else: cnt['other']+=1; continue
        cnt[lay]+=k; cnt[lay+'_ha']+=p.area/1e4
        if m: feat('GET63-%s-%s-%d'%(lay[:2].upper(),r['RECNO'],i),lay,'detail','Woods' if lay=='woods' else 'Orchard','MultiLineString',[LL(q) for q in m],'S902','AI-extracted','medium',20,PK+' The area is theirs; the trees in it are marks, not single trees.')
T=[p[0][0] for r,p in layer('tree63') if BX.contains(Point(p[0][0]))]; cnt['trees']=len(T)
m=[]; 
for x,y in T: m+=[ring(x,y,3.0)]+shade(x,y,3.0,2)[:1]
if m: feat('GET63-TREES','trees','detail','Trees outside the woods','MultiLineString',[LL(q) for q in m],'S902','AI-extracted','medium',20,PK)
# fences by kind
K=pickle.load(open(KINDS,'rb')); by={}
for rec,s,k,q,u in K:
    k={'none':'?'}.get(k,k)
    for l in lines(s.intersection(BX)): by.setdefault(k,[]).append(l); cnt['fence_'+k+'_m']+=l.length
nm={'worm':'Worm fence','post':'Post and rail fence','stone':'Stone wall','?':'Fence, kind not read'}
for k,L in by.items():
    L=lines(linemerge(MultiLineString(L))) if len(L)>1 else L; m=[]
    for l in L: m+= [zig(l)] if k=='worm' else dashdot(l) if k=='post' else dots(l) if k=='stone' else [list(l.coords)]
    for i in range(0,len(m),400): feat('GET63-FE-%s-%d'%(k.replace('?','X'),i//400),'fences','detail',nm[k],'MultiLineString',[LL(q) for q in m[i:i+400]],'S901','AI-extracted','low' if k=='?' else 'medium',20,PK+' The kind is read from Warren\'s marks by program.')
# water
wide=[]; 
for r,parts in layer('stmpy63'):
    g=Polygon(parts[0],[p for p in parts[1:] if len(p)>3]).buffer(0).intersection(BX)
    for p in polys(g):
        if p.area<40: continue
        wide.append(p); feat('GET63-RUN-W%d'%len(wide),'runs','water','Willoughby Run','Polygon',[LL(p.exterior.coords)]+[LL(h.coords) for h in p.interiors],'S902','AI-extracted','medium',20,PK)
W=unary_union(wide).buffer(7) if wide else None; n=0
for r,parts in layer('stream63'):
    for p in parts:
        if len(p)<2: continue
        g=LineString(p).intersection(BX); g=g.difference(W) if W is not None else g
        for l in lines(g):
            if l.length<15: continue
            n+=1; feat('GET63-RUN-%d'%n,'runs','stream','A run','LineString',LL(l.simplify(.8).coords),'S902','AI-extracted','medium',20,PK,width_m=3,min_px=.9)
# roads: today's line of the old road
RD={'Chambersburg Road':('Chambersburg Pike','main'),'Herrs Ridge Road':('Herr Ridge road','minor'),'Old Mill Road':('Old Mill road','minor'),'Mummasburg Road':('Mummasburg road','main'),'Buford Avenue':('Chambersburg Pike','main'),'Fairfield Road':('Fairfield road','main'),'Springs Avenue':None}
def unpack(s):
    x=y=0;o=[]
    for i,q in enumerate(s.split(';')): a,b=map(int,q.split(',')); x,y=(a,b) if i==0 else (x+a,y+b); o.append((x/1e5,y/1e5))
    return np.array(o)
B=json.load(open(os.path.join(ROOT,'playbacks','gettysburg','battle.json'))); rr=[]; roads={}
for k,c,nme,s in B['base']['lines']:
    p=unpack(s); l=LineString(F.xy(p[:,1],p[:,0]))
    if k=='rail': rr+=lines(l.intersection(BX))
    elif k=='road' and RD.get(nme): roads.setdefault(nme,[]).extend(lines(l.intersection(BX)))
for nme,L in roads.items():
    for i,l in enumerate(lines(linemerge(MultiLineString(L)) if len(L)>1 else L[0])):
        if l.length>40: feat('GET63-RD-%s-%d'%(nme.split()[0].upper(),i),'roads','road',RD[nme][0],'LineString',LL(l.coords),'S901','traced','medium',20,'Warren\'s road; today\'s road lies on his line to about 5 m at the median, so today\'s line is drawn.',**{'class':RD[nme][1]},name=RD[nme][0])
bed=max(lines(linemerge(MultiLineString(rr))) if len(rr)>1 else rr,key=lambda l:l.length); print('bed',bed.length,len(rr))
m=[]
for s in (4.2,-4.2): o=bed.parallel_offset(abs(s),'left' if s>0 else 'right'); m+=[list(q.coords) for q in lines(o)]
feat('GET63-BED','railroad','detail','The unfinished railroad bed: no track in July 1863','MultiLineString',[LL(q) for q in m],'S901','traced','medium',20,'Warren draws the bed; today\'s railroad lies on it.')
# houses, off Warren's scan
g=cv2.imread(SCAN,0); c=F.ground_to_warren([39.8505,39.8505,39.8245,39.8245],[-77.2755,-77.2345,-77.2345,-77.2755]); x0,y0=c.min(0).astype(int); x1,y1=c.max(0).astype(int); q=(g[y0:y1,x0:x1]<95).astype(np.uint8)
o=cv2.morphologyEx(q,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(8,8))); n,lab,st,cen=cv2.connectedComponentsWithStats(o); H=[]
for i in range(1,n):
    a=st[i,4]; 
    if a<70 or a>1600: continue
    cn=max(cv2.findContours((lab==i).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len); rc=cv2.minAreaRect(cn); w,h=rc[1]; w+=1; h+=1
    if min(w,h)<8 or a/(w*h)<.6 or max(w,h)/min(w,h)>3.4: continue
    px=cv2.boxPoints(rc)+[x0,y0]; ll=F.warren_to_ground(px); P=Polygon(F.xy(ll[:,0],ll[:,1]))
    if BX.contains(P.centroid): H.append((P,px))
print('houses',len(H))
m=[]; 
# picked by eye from the 273 dark blocks the program found: the rest are trees, letters, bridges and slopes
GOOD=set([13, 21, 26, 42, 43, 44, 45, 51, 52, 53, 56, 57, 64, 69, 70, 72, 73, 74, 75, 76, 79, 83, 84, 85, 87, 95, 97, 98, 102, 104, 105, 106, 109, 112, 113, 116, 119, 121, 123, 127, 128, 129, 130, 131, 132, 134, 135, 136, 137, 142, 144, 149, 150, 152, 166, 168, 170, 171, 175, 178, 180, 183, 185, 190, 191, 194, 195, 196, 198, 199, 200, 201, 202, 204, 206, 207, 208, 209, 210, 211, 212, 213, 214, 215, 216, 217, 218, 220, 221, 222, 223, 224, 225, 226, 227, 228, 229, 231, 233, 234, 236, 238, 240, 241, 242, 243, 244, 245, 246, 247, 248, 249, 250, 253, 255, 258, 259, 260, 262, 263, 265, 266, 267, 268, 269, 271])
for i,(P,_) in enumerate(H):
    if i in GOOD: m+=house(P)
feat('GET63-HOUSES','houses','detail','Houses and barns','MultiLineString',[LL(q) for q in m],'S901','AI-extracted','medium',20,'Solid black blocks taken from Warren\'s scan by program.')
json.dump(dict(type='FeatureCollection',sheet=SHEET,features=OUT),open(OUTF,'w'),separators=(',',':'))
print({k:round(v) for k,v in cnt.items()}); print(len(OUT),'features')
