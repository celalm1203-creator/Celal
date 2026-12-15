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
