"""The test: 130 strips the classifier had not seen, judged by eye."""
from cls import *
P=pickle.load(open('pieces.pkl','rb')); K=pickle.load(open('kinds.pkl','rb')); T=np.load('test_idx.npy')
S="0x1w2w3x4x5w6x7p8w9w10p11w13x14p15w16w17w19w20w21p22x23p25w26w28x29w30w31w32x33w34x35w36s37x38w39w40x41w42p43w44p45w46w47w48w49w50w51s52p53x54p55w56w57s58w59w60w61w62w63x64w65w66x67p68p69p70w71x72w74w75x76w77p79w80x81w82x84w85w86x87w88w89w90p91w94w95w96w97x98w99w100x101p102w103w104p105x106w107x108w109w110w111w112w113w115p116w117p119p120x121p122p123x124w125w126w127w128w129x"
t={int(a):b for a,b in re.findall(r'(\d+)([wpsx])',S)}; C=Counter((v,K['fin'][T[k]]) for k,v in t.items()); print(sorted(C.items()))
f={k:v for k,v in t.items() if v!='x'}; print('fence visible',len(f),'right',sum(K['fin'][T[k]]==v for k,v in f.items()),'wrong',sum(K['fin'][T[k]] not in(v,'?') for k,v in f.items()),'blank',sum(K['fin'][T[k]]=='?' for k,v in f.items()))
x=[k for k,v in t.items() if v=='x']; print('no fence mark',len(x),'left blank',sum(K['fin'][T[k]]=='?' for k in x),[ (k,K['fin'][T[k]]) for k in x if K['fin'][T[k]]!='?'])
