import sys,json
from PIL import Image,ImageDraw
S=2688/2000; im=Image.open('ref/sheet.jpg').convert('RGB')
def g(name,box,ax,gr,k,sx=1,step=20,out=None):
    c=im.crop([round(v*S) for v in box]).resize((round((box[2]-box[0])*k),round((box[3]-box[1])*k)),Image.LANCZOS);d=ImageDraw.Draw(c)
    for u in range(-700,700,step):
        X=(ax+u-box[0])*k; Y=(gr-u-box[1])*k; big=u%100==0; col=(255,0,0) if big else (0,110,255)
        if 0<=X<c.width: d.line([(X,0),(X,c.height)],fill=col,width=1); d.text((X+1,1),str(u),fill=(200,0,0))
        if 0<=Y<c.height: d.line([(0,Y),(c.width,Y)],fill=col,width=1); d.text((1,Y),str(u),fill=(200,0,0))
    c.save(out or f'rev/grid_{name}.png')
if __name__=='__main__':
    g('front_up',(200,170,480,400),337.5,640,5); g('front_arm',(330,170,600,650),337.5,640,3.2)
    g('front_low',(170,370,500,650),337.5,640,4.5)
    g('side_head',(690,170,960,400),1020,641,5.5); g('side_body',(840,170,1220,450),1020,641,4)
    g('side_arm',(770,340,1020,650),1020,641,4.5); g('side_leg',(960,320,1370,650),1020,641,3.7)
    g('back',(1410,170,1925,645),1668,638,3)
    g('top',(330,700,965,1062),600,882,2.4); g('bottom',(1070,700,1705,1062),1340,880,2.4)
