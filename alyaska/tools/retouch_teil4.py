from PIL import Image, ImageFilter, ImageDraw
def patch(img, box, dx, dy=0, feather=10):
    x0,y0,x1,y1 = box
    src = img.crop((x0+dx,y0+dy,x1+dx,y1+dy))
    W,H = img.size; P=3*feather
    m = Image.new("L",(x1-x0+2*P,y1-y0+2*P),0)
    l = 0 if x0==0 else P+feather; t = 0 if y0==0 else P+feather
    r = x1-x0+2*P if x1==W else x1-x0+P-feather; b = y1-y0+2*P if y1==H else y1-y0+P-feather
    ImageDraw.Draw(m).rectangle((l,t,r,b),fill=255)
    m = m.filter(ImageFilter.GaussianBlur(feather/2)).crop((P,P,P+x1-x0,P+y1-y0))
    img.paste(src,(x0,y0),m)
jobs = {
 "L4_04":[((0,715,80,768),90),((1210,722,1344,768),-150)],
 "L4_08":[((0,720,75,768),90)],
 "L4_09":[((0,720,100,768),110)],
 "L4_14":[((1230,700,1344,768),-130)],
 "L4_01":[((1250,700,1344,768),-110)],
}
for n,ps in jobs.items():
    im = Image.open(f"assets/teil4/orig/{n}.jpg").convert("RGB")
    for b,dx in ps: patch(im,b,dx)
    im.save(f"assets/teil4/{n}.jpg",quality=95)
S='/tmp/claude-0/s/940348091094/scratchpad/'
c=Image.new('RGB',(1040,360))
for k,(n,x) in enumerate([("L4_04",0),("L4_04",1084),("L4_08",0),("L4_09",0),("L4_14",1084),("L4_01",1084)]):
    a=Image.open(f"assets/teil4/{n}.jpg").crop((x,648,x+260,768)).resize((347,120))
    c.paste(a,((k%3)*347,(k//3)*120))
c.save(S+'sigfix.png')

jobs2 = {
 "L4_16":[((22,636,58,668),0,-40),((1225,634,1310,672),-130,0),((455,716,880,766),0,-60),((455,748,880,762),-420,0)],
 "L4_24":[((1128,658,1212,708),0,55)],
}
for n,ps in jobs2.items():
    im = Image.open(f"assets/teil4/orig/{n}.jpg").convert("RGB")
    for b,dx,dy in ps: patch(im,b,dx,dy,feather=6)
    im.save(f"assets/teil4/{n}.jpg",quality=95)

# L4_18 v2: Hörner entfernen, Signatur
im = Image.open("assets/teil4/orig/L4_18.jpg").convert("RGB")
patch(im,(478,336,520,384),-45,0,feather=6)
patch(im,(482,380,524,408),40,22,feather=6)
patch(im,(636,338,728,430),100,0,feather=6)
patch(im,(1280,740,1344,768),-120,0,feather=6)
im.save("assets/teil4/L4_18.jpg",quality=95)
