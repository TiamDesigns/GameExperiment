# Cut the five views out of the sheet as clean mattes. Units: "u" = one pixel of the sheet scaled to 2000 wide.
import numpy as np, json
from PIL import Image, ImageDraw, ImageFilter
S=2688/2000
im=Image.open('ref/sheet.jpg').convert('RGB')
# view: box (u), axis column (u), ground row (u)
V=dict(front=((70,165,605,655),337.5,640),side=((685,165,1365,655),1020,641),back=((1405,165,1932,655),1668,638),
       top=((330,700,965,1062),None,None),bottom=((1070,700,1705,1062),None,None))
bgim=im.filter(ImageFilter.GaussianBlur(1))
for n,(b,ax,g) in V.items():
    px=[round(v*S) for v in b]; c=im.crop(px); a=np.asarray(c).astype(np.int16)
    h,w=a.shape[:2]
    # the paper is a soft gradient: fit a plane to the border pixels, then take the distance from it
    yy,xx=np.mgrid[0:h,0:w]; bd=np.zeros((h,w),bool); bd[:6]=bd[-6:]=1; bd[:,:6]=bd[:,-6:]=1
    A=np.c_[np.ones(bd.sum()),xx[bd],yy[bd]]
    bg=np.stack([(lambda k:k[0]+k[1]*xx+k[2]*yy)(np.linalg.lstsq(A,a[bd][:,i],rcond=None)[0]) for i in range(3)],-1)
    d=np.abs(a-bg).max(-1)
    line=(d>38)
    f=Image.fromarray((line*255).astype(np.uint8)).convert('L')
    for s in [(x,y) for x in range(0,w,20) for y in (0,h-1)]+[(x,y) for y in range(0,h,20) for x in (0,w-1)]:
        if f.getpixel(s)==0: ImageDraw.floodfill(f,s,128)
    m=(np.asarray(f)!=128)
    M=Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))
    # drop specks: keep components reached from big seeds
    M.save(f'ref/mask_{n}.png'); c.save(f'ref/{n}.png'); print(n,w,h,m.mean().round(3), np.argwhere(np.asarray(M)>0).min(0)/S+[b[1],b[0]],np.argwhere(np.asarray(M)>0).max(0)/S+[b[1],b[0]])
json.dump({n:dict(box=b,axis=ax,ground=g) for n,(b,ax,g) in V.items()},open('ref/views.json','w'))
sh=Image.new('L',(1900,1050))
sh.paste(Image.open('ref/mask_front.png'),(0,0));sh.paste(Image.open('ref/mask_side.png').resize((760,548)),(740,0))
sh.paste(Image.open('ref/mask_back.png').resize((380,353)),(1510,0));sh.paste(Image.open('ref/mask_top.png'),(0,560).__class__((0,560)));sh.paste(Image.open('ref/mask_bottom.png'),(950,560));sh.save('rev/masks.png')
