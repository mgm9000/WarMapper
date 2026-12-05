"""R-8 (4 Dec 2026, Opus; Morgan's E4: "Regulus's and the second squadron's lines cross"). Play the phase-clock moves of a battle file as the player does (rules.phase_moves start, rules.unfold) and list every pair of units whose
drawn lines or ship marks touch while they move but not where they start or end (a crossing made by the move). Flagships are drawn as a 250 m mark;
two marks closer than 100 m touch. A battle file only, no browser.

    python3 tests/orientation/check_battle_crossings.py playbacks/ecnomus/battle.json            every pair
    python3 tests/orientation/check_battle_crossings.py playbacks/ecnomus/battle.json --enemy    only units of opposing sides

It prints one line a crossing (the phase it starts, the two units and rows, the share of the move where they touch). With --strict it
exits 1 if any pair of opposing sides crosses. Report only by default: in a land battle opposing bodies meet and pass on purpose
(Zama's elephants through the lanes, Cannae's envelopment), so each line is a thing to look at on the page, not a fault.
It approximates the player (rules.unfold, rules.phase_moves "start"); look at the page for the last word."""
import json,sys,math,itertools
b=json.load(open(sys.argv[1])); only_enemy='--enemy' in sys.argv
K=math.cos(math.radians((b.get('view') or {}).get('origin',[0,37.04])[1]))
P=lambda p:(p[0]*111.32*K,p[1]*110.57)
side={u['id']:u['side'] for u in b['units']}
def plen(g): return sum(math.dist(g[i],g[i-1]) for i in range(1,len(g)))
def along(g,f):
    L=plen(g); 
    if L==0: return g[0]
    d=f*L
    for i in range(1,len(g)):
        s=math.dist(g[i],g[i-1])
        if d<=s or i==len(g)-1: t=d/s if s else 0; return (g[i-1][0]+(g[i][0]-g[i-1][0])*t,g[i-1][1]+(g[i][1]-g[i-1][1])*t)
        d-=s
def rs(g,n): return [along(g,i/(n-1)) for i in range(n)]
def sub(g,a,c,n): return [along(g,a+(c-a)*i/(n-1)) for i in range(n)]
def lerp(a,c,f):
    n=max(len(a),len(c)); a=a+[a[-1]]*(n-len(a)); c=c+[c[-1]]*(n-len(c))
    return [(a[i][0]+(c[i][0]-a[i][0])*f,a[i][1]+(c[i][1]-a[i][1])*f) for i in range(n)]
def blend(a,c,f):
    if len(a)<2 or len(c)<2: return lerp(a,c,f)
    same=math.dist(a[0],c[0])+math.dist(a[-1],c[-1]); flip=math.dist(a[0],c[-1])+math.dist(a[-1],c[0])
    if len(a)==len(c) and same<=flip: return lerp(a,c,f)
    La,Lb=plen(a),plen(c)
    if La>Lb: return blend(c,a,1-f)
    A=rs(a,25); Bm=c[::-1] if flip<same else c; r=min(1,La/Lb) if Lb else 1; s=r+(1-r)*f
    return lerp(A,sub(Bm,0.5-s/2,0.5+s/2,25),f)
def segs(g):
    if len(g)==1: x,y=g[0]; h=0.125; return [((x-h,y),(x+h,y)),((x,y-h),(x,y+h))]
    return list(zip(g,g[1:]))
def cr(o,p,q): return (p[0]-o[0])*(q[1]-o[1])-(p[1]-o[1])*(q[0]-o[0])
def psd(p,a,c):
    dx,dy=c[0]-a[0],c[1]-a[1]; L=dx*dx+dy*dy; t=0 if L==0 else max(0,min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L))
    return math.dist(p,(a[0]+t*dx,a[1]+t*dy))
def hit(g1,g2):
    S1,S2=list(zip(g1,g1[1:])) or [(g1[0],g1[0])],list(zip(g2,g2[1:])) or [(g2[0],g2[0])]
    for a,c in S1:
        for d,e in S2:
            if min(psd(a,d,e),psd(c,d,e),psd(d,a,c),psd(e,a,c))<0.1: return True
    for a,c in segs(g1):
        for d,e in segs(g2):
            if cr(a,c,d)*cr(a,c,e)<0 and cr(d,e,a)*cr(d,e,c)<0: return True
    return False
tr={}
for t in b['tracks']:
    st=[s for s in t['steps'] if s.get('show') and s.get('at')]
    if st: tr[t['unit']]=[(s['show'][0],s['show'][1],s['id'],[P(p) for p in s['at']]) for s in st]
starts=sorted({s[0] for v in tr.values() for s in v})
def state(u,tm,f):
    ks=tr[u]
    for i,(a,c,i_d,g) in enumerate(ks):
        if a==tm and i>0 and ks[i-1][1]==tm: return blend(ks[i-1][3],g,f), ks[i-1][2]+'->'+i_d
        if a<=tm<c: return g,i_d
    return None,None
bad=0
for tm in starts[1:]:
    for x,y in itertools.combinations(tr,2):
        if only_enemy and side[x]==side[y]: continue
        st=[(state(x,tm,f/60),state(y,tm,f/60)) for f in range(61)]
        if any(a[0] is None or c[0] is None for a,c in st): continue
        h=[hit(a[0],c[0]) for a,c in st]
        if any(h[1:-1]) and not h[0] and not h[-1]:
            fs=[i/60 for i in range(61) if h[i]]
            en=side[x]!=side[y]; bad+=en
            print('%s %s  %s %s x %s %s  at %d-%d%% of the move'%('ENEMY ' if en else 'friend',tm,x,st[1][0][1],y,st[1][1][1],fs[0]*100,fs[-1]*100))
print('%s: %s'%(sys.argv[1], 'no opposing lines cross' if not bad else '%d crossing(s) of opposing sides'%bad)); sys.exit(1 if bad and "--strict" in sys.argv else 0)
