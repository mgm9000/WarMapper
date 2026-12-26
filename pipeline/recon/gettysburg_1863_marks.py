"""Warren's marks, drawn as lines for the Gettysburg 1863 reconstruction (25 Dec 2026; the look Morgan chose, "panel 3"). Everything is in metres; each function gives a list of lines.

woodmarks: cloud-shaped trees in mixed sizes with short strokes at the lower right, none touching another. orchmarks: rows of small circles. zig: a worm fence. dashdot: post and rail. dots: a stone wall
(Warren's own key says "Stone-wall by continuous dots", not a solid line). house: a solid black block, made of strokes, which holds to about zoom 17.
The battle file rounds to about a metre, so nothing here is worth drawing finer than that.
"""
import math
import numpy as np
from shapely.geometry import Point
from shapely.ops import substring
from shapely.prepared import prep


def cloud(x,y,r,rng):
    n=int(rng.integers(5,8)); a0=rng.uniform(0,6.3); pts=[]
    for i in range(n):          # scallops: out, out, in
        for f,rr in ((.12,1.0),(.5,1.12),(.88,1.0),(1.0,.74)): a=a0+(i+f)*2*math.pi/n; q=r*rr*rng.uniform(.93,1.07); pts.append((x+q*math.cos(a),y+q*math.sin(a)))
    return pts+[pts[0]]
def ring(x,y,r,n=7): return [(x+r*math.cos(i*2*math.pi/n+.4),y+r*math.sin(i*2*math.pi/n+.4)) for i in range(n+1)]
def shade(x,y,r,k):             # short strokes at the lower right
    o=[]
    for i in range(k): t=(i+.5)/k-.5; cx,cy=x+r*(.95-t*.75),y-r*(.75+t*.95)+0; o.append([(cx-r*.28,cy-r*.12),(cx+r*.42,cy+r*.28)])
    return o
def woodmarks(poly,rng,per_ha=1.0):
    """Trees of mixed size, none touching another: big ones first."""
    out=[]; placed=[]; A=poly.area/1e4; x0,y0,x1,y1=poly.bounds; inn=prep(poly.buffer(-2)); cell={}
    def free(x,y,r):
        for i in range(int(x//16)-1,int(x//16)+2):
            for j in range(int(y//16)-1,int(y//16)+2):
                for a,b,c in cell.get((i,j),()):
                    if (a-x)**2+(b-y)**2<(c+r)**2: return False
        return True
    for r0,r1,gap,want in ((6.2,7.6,3.2,13),(4.2,5.6,2.4,16),(1.7,2.5,1.6,22)):
        n=int(round(want*A*per_ha)); t=0; k=0
        while k<n and t<n*14+30:
            t+=1; x,y=rng.uniform(x0,x1),rng.uniform(y0,y1); r=rng.uniform(r0,r1)
            if not inn.contains(Point(x,y)) or not free(x,y,r+gap): continue
            cell.setdefault((int(x//16),int(y//16)),[]).append((x,y,r+gap)); k+=1; placed.append((x,y,r))
    for x,y,r in placed: out+= [cloud(x,y,r,rng)]+shade(x,y,r,3) if r>4 else [ring(x,y,r)]
    return out,len(placed)
def orchmarks(poly,rng,step=17):
    mr=poly.minimum_rotated_rectangle; c=np.array(mr.exterior.coords); e=max(zip(c,c[1:]),key=lambda q:np.hypot(*(q[1]-q[0]))); d=(e[1]-e[0])/np.hypot(*(e[1]-e[0])); n=np.array([-d[1],d[0]]); m=np.array(poly.centroid.coords[0]); L=int(np.hypot(*(np.ptp(c,axis=0)))/step)+2; out=[]; k=0; inn=prep(poly.buffer(-2.5))
    for i in range(-L,L+1):
        for j in range(-L,L+1):
            p=m+d*i*step+n*j*step
            if inn.contains(Point(p)): out+=[ring(p[0],p[1],2.9)]+shade(p[0],p[1],2.9,2)[:1]; k+=1
    return out,k
def zig(l,period=8.5,amp=1.5):
    n=max(2,int(round(l.length/(period/2)))); P=np.array([l.interpolate(t,normalized=True).coords[0] for t in np.linspace(0,1,n+1)]); T=np.gradient(P,axis=0); T/=np.hypot(*T.T)[:,None]+1e-9; s=np.where(np.arange(n+1)%2,1,-1)[:,None]*amp; return P+np.c_[-T[:,1],T[:,0]]*s
def cut(l,a,b): return list(substring(l,a,b).coords)
def dashdot(l): 
    o=[]; s=0
    while s<l.length: o.append(cut(l,s,min(l.length,s+13))); s+=16.5; 
    s=14.2
    while s+1.6<l.length: o.append(cut(l,s,s+1.6)); s+=16.5
    return [q for q in o if len(q)>1]
def dots(l,gap=4.6): return [cut(l,s,min(l.length,s+1.8)) for s in np.arange(0,l.length-1.8,gap)]
def house(poly,step=.6):      # solid black: its outline, and strokes both ways laid close enough to fill it
    mr=poly.minimum_rotated_rectangle; c=np.array(mr.exterior.coords)[:4]; o=[list(map(tuple,c))+[tuple(c[0])]]
    for a,b,d,e in ((c[0],c[1],c[3],c[2]),(c[1],c[2],c[0],c[3])):
        n=max(2,int(np.hypot(*(d-a))/step)); o.append([q for i in range(1,n) for q in ((tuple(a+(d-a)*i/n),tuple(b+(e-b)*i/n))[::1 if i%2 else -1])])   # one stroke to and fro
    return o
