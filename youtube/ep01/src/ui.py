"""スマホ画面(独自デザインの再現イメージ)"""
from PIL import Image,ImageDraw,ImageFont
import sys,os
F=os.environ['FONTS'];O=sys.argv[1];os.makedirs(O,exist_ok=True);W,H=1080,2200
f=lambda n,s:ImageFont.truetype(f'{F}/{n}.ttf',s)
def base(bg=(244,241,234)):
    i=Image.new('RGB',(W,H),bg);return i,ImageDraw.Draw(i)
def c(d,y,t,ft,col,x=W/2):d.text((x,y),t,font=ft,fill=col,anchor='mm')
NV=(24,38,62);OR=(226,104,28);GY=(128,130,136)
def head(d):d.rectangle((0,0,W,300),fill=NV);c(d,205,'クルマの査定',f('zen',74),(255,255,255))
i,d=base();head(d)
for k,(a,b) in enumerate((('年式','2020年'),('走行距離','8,500km'),('ボディ','軽自動車'),('お名前','●●●●'))):
    y=420+k*300;d.text((100,y),a,font=f('zen',50),fill=GY);d.rounded_rectangle((90,y+72,W-90,y+220),30,fill='white',outline=(205,203,196),width=4);d.text((130,y+146),b,font=f('zen',66),fill=NV,anchor='lm')
d.rounded_rectangle((90,1740,W-90,1950),50,fill=OR);c(d,1845,'申し込む',f('zenb',92),'white');i.save(O+'/form.png')
i,d=base();head(d);c(d,560,'お申し込みを受け付けました',f('zen',60),GY)
d.rounded_rectangle((60,760,W-60,1500),60,fill='white',outline=(215,212,204),width=5);c(d,880,'お車の相場',f('zenb',86),NV);c(d,1160,'51.5',f('zenb',290),NV,400);c(d,1215,'万円〜',f('zenb',100),NV,810)
i.save(O+'/result.png')
def notif(n):
    i=Image.new('RGB',(W,H),(20,30,54));d=ImageDraw.Draw(i)
    for y in range(H):d.line((0,y,W,y),fill=(int(18+40*y/H),int(28+26*y/H),int(56+30*y/H)))
    c(d,430,'19:42' if n<4 else '9:15',f('zen',230),'white')
    for k in range(n):
        y=720+k*330;d.rounded_rectangle((50,y,W-50,y+290),60,fill=(238,238,240));d.rounded_rectangle((95,y+70,245,y+220),36,fill=OR);d.line((120,y+105,170,y+150,220,y+105),fill='white',width=12);d.rectangle((118,y+103,222,y+187),outline='white',width=12)
        d.text((290,y+70),'入札がありました',font=f('zenb',74),fill=NV);d.text((290,y+175),f'{k+1}通目のお知らせ',font=f('zen',52),fill=GY)
    i.save(O+f'/n{n}.png')
for n in range(5):notif(n)
for t in('17:59','18:00'):
    i=Image.new('RGB',(W,H),(14,18,34));d=ImageDraw.Draw(i);c(d,900,t,f('zenb',330),'white');c(d,1180,'査定額の公開',f('zen',72),(190,196,214));d.rounded_rectangle((240,1300,840,1312),6,fill=(70,78,104));d.rounded_rectangle((240,1300,240+(585 if t[1]=='7' else 600),1312),6,fill=OR);i.save(O+'/'+('t0' if t[1]=='7' else 't1')+'.png')
