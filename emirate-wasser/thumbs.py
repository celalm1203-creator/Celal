from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import glob, sys
B='/usr/share/fonts/opentype/inter/Inter-Black.otf'
W,H=1280,720
def F(s): return ImageFont.truetype(B,s)
def load(p): return Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS)
def text(d,xy,s,size,fill,stroke=12,anchor='la',sc='#1a1410'):
    d.text(xy,s,font=F(size),fill=fill,stroke_width=stroke,stroke_fill=sc,anchor=anchor)
def pill(d,xy,s,size,bg='#e0281e',fg='white',anchor='l'):
    f=F(size); w=d.textlength(s,font=f); x,y=xy; h=size*1.45
    if anchor=='c': x-=w/2+24
    d.rounded_rectangle([x,y,x+w+48,y+h],radius=h/2.4,fill=bg,outline='#1a1410',width=6)
    d.text((x+24,y+h/2),s,font=f,fill=fg,anchor='lm')
def shadowgrad(im,side='left',k=0.55):
    g=Image.new('L',(W,H)); gd=ImageDraw.Draw(g)
    for x in range(W):
        v=int(255*k*max(0,1-x/(W*0.6))) if side=='left' else int(255*k*max(0,(x-W*0.4)/(W*0.6)))
        gd.line([(x,0),(x,H)],fill=v)
    return Image.composite(Image.new('RGB',(W,H),'black'),im,g)
st=lambda pat: glob.glob(pat)[0]
# --- 1: KEIN WASSER?
im=load(st('stills_thumb2/still_00_*'))
im=ImageEnhance.Color(im).enhance(1.25); im=shadowgrad(im,'left',0.6); d=ImageDraw.Draw(im)
text(d,(48,60),'KEIN',150,'#ffffff',14)
text(d,(48,215),'WASSER?',150,'#2ea8ff',14)
pill(d,(52,420),'0 Flüsse · 0 Seen',54)
text(d,(56,540),'Aber Springbrunnen',44,'#ffd23f',8)
text(d,(56,600),'& Skihalle?!',44,'#ffd23f',8)
im.save('out/thumbs/kapak1_kein_wasser.jpg',quality=92)
# --- 2: green vs desert split
a=load(st('stills_thumb/still_08_*')); b=load(st('stills_thumb/still_05_*'))
a=ImageEnhance.Color(a).enhance(1.3)
m=Image.new('L',(W,H)); ImageDraw.Draw(m).polygon([(0,0),(W*0.56,0),(W*0.44,H),(0,H)],fill=255)
im=Image.composite(a,b,m); d=ImageDraw.Draw(im)
d.line([(W*0.56,0),(W*0.44,H)],fill='white',width=14); d.line([(W*0.56,0),(W*0.44,H)],fill='#1a1410',width=5)
pill(d,(30,30),'vor 9.000 Jahren',46,'#2e9b3c')
pill(d,(W-330,30),'HEUTE',46,'#e0281e')
text(d,(W/2,470),'HIER WAR',112,'#ffffff',14,'mm')
text(d,(W/2,600),'ALLES GRÜN?!',112,'#7CFF6B',14,'mm')
im.save('out/thumbs/kapak2_war_gruen.jpg',quality=92)
# --- 3: drinking the sea
im=load('stills_thumb2/still_00_5.0s.png'); im=ImageEnhance.Color(im).enhance(1.2); im=shadowgrad(im,'left',0.45); d=ImageDraw.Draw(im)
text(d,(44,50),'SIE TRINKEN',112,'#ffffff',13)
text(d,(44,185),'DAS MEER!',140,'#2ea8ff',14)
pill(d,(50,375),'909 Mio. Liter am Tag',50)
text(d,(54,490),'Wie geht das?',58,'#ffd23f',9)
im.save('out/thumbs/kapak3_trinken_meer.jpg',quality=92)
