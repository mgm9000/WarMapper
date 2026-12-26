"""Crops of Warren's scan with lines laid on them (ground in metres from the Diamond)."""
import os
import sys; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(HERE,'..','..','georef'),os.path.join(HERE,'..')]
import cv2,numpy as np, gettysburg_warren_fits as F
from gettysburg_unit_shift import layer
G=cv2.imread('warren.jpg')
def px(P): P=np.atleast_2d(np.asarray(P,float)); ll=F.latlon(P); return F.ground_to_warren(ll[:,0],ll[:,1])
def crop(cx,cy,half,scale=2,draw=()):  # ground metres
    c=px((cx,cy))[0]; h=half/1.21; x0,y0=int(c[0]-h),int(c[1]-h); s=G[max(0,y0):y0+int(2*h),max(0,x0):x0+int(2*h)].copy()
    s=cv2.resize(s,None,fx=scale,fy=scale,interpolation=cv2.INTER_CUBIC); x0=max(0,x0); y0=max(0,y0)
    for P,col in draw:
        if len(P)>1: cv2.polylines(s,[np.int32((px(P)-[x0,y0])*scale*8)],False,col,1,cv2.LINE_AA,3)
    return s
