"""Prints contrast numbers for the test renders. Usage: python3 measure.py folder"""
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as nd
D=sys.argv[1]
def lab(a):
    c=a/255.; c=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
    x=c@np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]]).T/np.array([.9505,1,1.089])
    f=np.where(x>.008856,np.cbrt(x),7.787*x+16/116); return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def hsv_s(p): m=p.max(-1); return 100*np.where(m>0,(m-p.min(-1))/np.maximum(m,1),0)
for d in (55,20):
    for m in ("plain","rules"):
        im=np.asarray(Image.open(f"{D}/{m}_{d}.png").convert("RGB")).astype(float); L=lab(im)
        k=np.asarray(Image.open(f"{D}/{m}_{d}_mask.png").convert("L"))>128
        lb,n=nd.label(nd.binary_dilation(k,iterations=2)); 
        for i in range(1,n+1):
            h=(lb==i)&k
            if h.sum()<150: continue
            ys,xs=np.where(h); mid=(ys.min()+ys.max())/2; up=h&(np.arange(len(h))[:,None]<=mid)
            ring=nd.binary_dilation(h,iterations=22)&~nd.binary_dilation(h,iterations=7)
            fl=np.median(L[ring],0); lit=np.percentile(L[up][:,0],75)
            print(f"{m} {d}m hero x={xs.mean():.0f}: {xs.max()-xs.min()+1}x{ys.max()-ys.min()+1}px area {h.sum()} | upper L p75 {lit:.0f} mean {L[up][:,0].mean():.0f} floor L {fl[0]:.0f} dE {np.linalg.norm(L[up]-fl,axis=-1).mean():.0f} sat {hsv_s(im[up]).mean():.0f}")
    for m in ("plain","rules"):
        im=np.asarray(Image.open(f"{D}/{m}_55.png").convert("RGB")).astype(float); L=lab(im)[...,0]
        for nme,b in dict(ground=(900,1060,60,400),deck=(620,660,880,1100),roofL=(400,460,430,500),rock=(790,840,425,480),leaf=(270,320,695,750)).items():
            c=L[b[0]:b[1],b[2]:b[3]]; s=hsv_s(im[b[0]:b[1],b[2]:b[3]])
            print(m,nme,f"L {c.mean():.0f} busyness(std) {c.std():.1f} sat {s.mean():.0f}")
    
