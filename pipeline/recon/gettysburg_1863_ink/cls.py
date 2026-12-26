"""The labels given by eye to the first 260 strips, and what is measured on a strip."""
import pickle,numpy as np
from scipy.ndimage import gaussian_filter1d
from collections import Counter
L0="0w1w2s3w4x5w6x7w8x9x10w11w12x13x14x15w16w17x18w19w20x21w22w23x24w25w26p27w28x29p30w31w32w33w34w35w36x37x38x39w40x41s42w43w44w45s46w47w48x49w50w51w52w53w54p55w56w58w59w60w61w62w63w64x65w66x67w69p70x71w73w74x75s76x77w78p79w80w81x82p83w84w85s86w87x88w89x90p91w92w93p94w95w96w97s98w99w100p101w102p103w104p105x106w107w108w109x110w111x112w114w115w116x117s118w119w120p121w122w123w124w125w126p127w128w129x130x131x132x133w134w135w136x137w138x139w140x141x142w143x144w145w146x147w148w149w150w151w152w153w154w155x156w157p158w159w160w161w162x163w164w165x166w167w168w169w170p171x172w173p174p175w176w177w178x179w180w181w182w183w184w185w186w187w188p189w190w191x192w193w194w195x196w197x198x199w200w201w202w203w204w205x206w208w209x210x211p212x213w214w215s216p217p218x219w220p221w222p223x224p225s226w227w228x229w230w231p232w233w234w235p236w237x238w239p240p241w242w243x244p245x246x247w248x249w250x251x252p253x254w255x256w257x258x259w"
import re
LAB={int(a):b for a,b in re.findall(r'(\d+)([wpsx])',L0)}
u=np.arange(-6,6.1,.5)
def feats(I):
    n=len(I); near=np.abs(u)<=2.5; far=(np.abs(u)>=4)
    c=I[:,near].max(1); cc=I[:,np.abs(u)<=1].mean(1); on=c>.5; f=[]
    ed=np.flatnonzero(np.diff(np.r_[0,on.astype(int),0])); runs=ed[1::2]-ed[::2]; g=ed[2::2]-ed[1:-1:2]; g2=g[(g>=1)&(g<=6)]
    f+=[on.mean(),len(runs)/n*50,np.median(runs) if len(runs) else 0,runs.max() if len(runs) else 0,(runs<6).sum()/n*50,((runs>=9)&(runs<=26)).sum()/n*50,len(g2)/n*50,g.max() if len(g) else 0,np.std(runs) if len(runs) else 0]
    mid=(np.abs(u)<=3.5); w=I[:,mid]**2; ctr=(w*u[mid]).sum(1)/(w.sum(1)+.05); hp=ctr-gaussian_filter1d(ctr,8,mode='nearest'); f+=[hp.std(),np.median(np.abs(hp))]
    def spec(s):
        s=(s-s.mean())*np.hanning(n); P=np.abs(np.fft.rfft(s,256))**2; fr=np.fft.rfftfreq(256); tot=P[2:].sum()+1e-6; return [P[(fr>1/b)&(fr<=1/a)].sum()/tot for a,b in ((4.5,8.5),(8.5,10),(10,12),(12,15),(15,22),(22,40))]
    f+=spec(hp)+spec(cc); f+=[cc.std(),cc.mean(),I[:,far].mean(),(I[:,near]>.5).mean(),(I[:,near]>.5).sum(1).mean()]
    th=(I>.5).sum(1); f+=[np.median(th),np.percentile(th,20),np.percentile(th,80)]
    a=cc-cc.mean(); v=(a*a).sum()+1e-6; ac=[(a[k:]*a[:-k]).sum()/v if k<n-8 else 0 for k in (5,6,7,8,9,14,18,22,26,30)]; f+=ac
    h=hp-hp.mean(); v=(h*h).sum()+1e-6; f+=[(h[k:]*h[:-k]).sum()/v if k<n-8 else 0 for k in (5,6,8,10,11,12,14)]
    f.append(n); return np.array(f)
def aug(I):
    o=[I,I[::-1],I[:,::-1],I[::-1,::-1]]; n=len(I)
    if n>56: o+=[I[:int(n*.75)],I[int(n*.25):],I[:int(n*.75),::-1],I[int(n*.25):][::-1]]
    return o
def data(P,idx,LAB):
    X=[];y=[];gr=[]
    for k,l in LAB.items():
        for J in aug(P[idx[k]]['I']): X.append(feats(J)); y.append(l); gr.append(k)
    return np.array(X),np.array(y),np.array(gr)
