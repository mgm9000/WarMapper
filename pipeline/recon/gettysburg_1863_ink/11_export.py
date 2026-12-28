"""Everything read off Warren's scan and moved on to it, in one file: gettysburg_1863_ink.json (longitude, latitude; packed as in the battle file)."""
import os
import json,pickle,sys,numpy as np,cv2
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
import battlefile as bf
from crop import *; from woodmove import moved; from move import move; from strips_trace import *; from picks import *; from others_poly import poly
from shapely.geometry import LineString,Polygon,box
from shapely.ops import unary_union
def gr(u): return F.xy(*F.warren_to_ground(np.asarray(u,float)).T)
def pk(P): ll=F.latlon(np.asarray(P,float)); return bf.pack([(b,a) for a,b in ll])
def rings(g,tol=1.2): return [[pk(q.exterior.simplify(tol).coords)]+[pk(h.simplify(tol).coords) for h in q.interiors if Polygon(h).area>150] for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>25]
OUT={'note':'Written by pipeline/recon/gettysburg_1863_ink/export.py from Warren\'s scan and the park\'s layers.'}
NEAT=box(-4990,-5640,3250,2915)
# fences
FN=[]; EYE=[LineString(gr(p)) for _,p in FENCES]
for k,p in pickle.load(open('fences.pkl','rb')):
    g=LineString(gr(p)).simplify(.7)
    if g.length<=9: continue
    if g.length<420 and any(np.hypot(*(np.array(g.interpolate(.5,normalized=True).coords[0])-np.array(e.interpolate(e.project(g.interpolate(.5,normalized=True))).coords[0])))<26 and e.buffer(30).contains(g) for e in EYE): continue   # the same fence, misplaced: the one read by eye stands
    FN.append([k,'program',pk(g.coords)])
for k,p in FENCES: FN.append([k,'eye',pk(LineString(gr(p)).coords)])
OUT['fences']=FN
OUT['oak_ridge_wall']=pk(gr(WALL))
# woods, orchards, wet ground, single trees
WD=[];OR=[];WET=[];drop=[]
wet={6,13,16,21,25,26,36,38,49,53,66,71,80,105,109,138,143,266,288,318,340,343}
rep={r[0]:r for r in pickle.load(open('woodrep.pkl','rb'))}
for r,parts in layer('raw','cover63'):
    n=r['RECNO']; k=r['COVER']; 
    if len(parts[0])<4: continue
    g,sc,_=moved(n,parts,k=='woods'); g=g.intersection(NEAT)
    if g.is_empty or g.area<60: continue
    if k=='woods':
        u=px(np.array([g.centroid.coords[0]]))[0]; margin=not(2200<u[0]<7000 and 1100<u[1]<9100); R=rep.get(n)
        if margin and R and sc<.08 and g.area<3e4 and (R[2]<.2 or u[0]>7500): drop.append(n); continue
        WD.append([n,'medium' if sc is None or sc>=.08 or g.area>8e4 else 'low',rings(g)])
    elif k=='orch': OR.append([n,rings(g)])
    elif n in wet: WET.append([n,rings(g)])
have=unary_union([poly([np.array(F.xy(*(np.array(x)[:,::-1].T))) for x in [[(a/1e5,b/1e5) for a,b in np.cumsum([tuple(map(int,q.split(','))) for q in ring.split(';')],0)] for ring in rg]]) for _,_,R in WD for rg in R]).buffer(6)
TR=[]
for n,u in WOODS:
    g=Polygon(gr(u)).buffer(0).intersection(NEAT).difference(have)
    if g.area>400: TR.append([n,rings(g)])
wood_all=unary_union([have]+[Polygon(gr(u)).buffer(0) for _,u in WOODS])
OUT.update(woods=WD,woods_traced=TR,orchards=OR,wet=WET,left_out_woods=drop)
T=np.array([p[0][0] for r,p in layer('raw','tree63')]); T=move(T); T=T[(T[:,0]>-4990)&(T[:,0]<3250)&(T[:,1]>-5640)&(T[:,1]<2915)]; OUT['trees']=[[int(round(b*1e5)),int(round(a*1e5))] for a,b in F.latlon(T)]
# houses
q=pickle.load(open('houses.pkl','rb')); P,G2,town=q['P'],q['G'],q['town']; first=set(np.load('hA.npy')[:420].tolist()); C2=q['C']
from shapely.geometry import Point
keep=[i for i in range(len(P)) if (not town[i] or i in FARM|EDGE) and ((i in first and i not in NOT) or i in YES or i in FARM|EDGE) and min(np.hypot(*(np.array(f)-C2[i])) for f in FLAGS)>30 and (i in IN_WOOD or not wood_all.contains(Point(G2[i].mean(0))))]
OUT['houses']=[[i,pk(gr(CORNERS[i]) if i in CORNERS else G2[i])] for i in keep]
g=cv2.imread('warren.jpg',0); x0,y0,x1,y1=4860,3130,5920,4470; ink=(g[y0:y1,x0:x1]<100).astype(np.uint8)
for a,b in ((4930,4970),(5014,5048),(5098,5132),(5174,5208),(5238,5268),(5306,5344),(5378,5408),(5438,5472),(5513,5545),(5582,5615)): ink[3820-y0:3862-y0,a-x0:b-x0]=0   # the town's name, printed across its blocks
ink[3738-y0:3762-y0,5300-x0:5336-x0]=0
rail=np.array([(4860,3640),(4915,3628),(5110,3617),(5300,3610),(5490,3600),(5560,3585),(5650,3560),(5920,3440)]); cv2.polylines(ink,[np.int32(rail-[x0,y0])],False,0,13)
o=cv2.morphologyEx(ink,cv2.MORPH_OPEN,np.ones((7,7),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(o); TB=[]
for i in range(1,n):
    if st[i,4]<58: continue
    m=(lab==i).astype(np.uint8); cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    c=cv2.approxPolyDP(max(cs,key=len),1.6,True)[:,0]
    if len(c)>=3 and any(Polygon(CORNERS[k]).buffer(1).contains(Polygon(c+[x0,y0]).centroid) for k in EDGE if k in CORNERS): continue   # a sliver of a house that is drawn whole (D-560)
    if len(c)>=3: TB.append(pk(gr(np.vstack([c,c[:1]])+[x0,y0])))
OUT['town']=TB
json.dump(OUT,open(sys.argv[1],'w'),separators=(',',':')); import os
print({k:len(v) for k,v in OUT.items() if isinstance(v,list)},'dropped',drop,os.path.getsize(sys.argv[1])//1024,'KB')
