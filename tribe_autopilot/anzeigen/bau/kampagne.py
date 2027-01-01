import sys,os,cv2,numpy as np
from PIL import Image,ImageOps,ImageDraw,ImageFont,ImageFilter,ImageEnhance
R='/home/user/the-tribe-bot/'; I=R+'tribe_autopilot/images/'; W,H=1080,1920
GOLD=(240,176,128); SCHILD=0; SCH=((770,95),(870,300)); WH=(255,255,255); K=(14,11,9)
AN=lambda s:ImageFont.truetype(R+'tribe_autopilot/fonts/Anton-Regular.ttf',s)
F=lambda s:ImageFont.truetype('InterB.ttf',s); O=lambda s:ImageFont.truetype(R+'tribe_autopilot/fonts/Oswald.ttf',s)
logo=Image.open(R+'docs/blinddate/logo.png').convert('RGBA'); logo.thumbnail((210,210))
def lade(n): return ImageOps.exif_transpose(Image.open(I+n+'.jpg')).convert('RGB')
def maske(n,*m):
    a=np.maximum.reduce([np.asarray(Image.open(f'model/{x}_{n}.png')).astype(np.float32) for x in m])/255
    return Image.fromarray((np.clip((a-.25)/.55,0,1)*255).astype(np.uint8))
def sk(im,w): return im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
def unten(c,foto,y1,rows=10):
    """letzte Zeilen des Fotos ruhig nach unten weiterziehen, dunkler werdend"""
    if y1>=H: return
    s=foto.crop((0,foto.height-rows,W,foto.height)).resize((W,1)).resize((W,H-y1)); z=np.asarray(s).astype(np.float32); z=cv2.GaussianBlur(z,(0,0),sigmaX=38,sigmaY=.1); s=Image.fromarray(z.astype(np.uint8)); c.paste(s,(0,y1))
def schatten(c,y0,y1,a):
    m=Image.fromarray(np.repeat((np.clip((np.arange(H)-y0)/(y1-y0),0,1)*a*255).astype(np.uint8)[:,None],W,1)); c.paste((8,7,7),(0,0),m)
def ueber(c,a):
    v=(np.clip(1-np.arange(H)/620,0,1)*a*255).astype(np.uint8); c.paste((8,10,16),(0,0),Image.fromarray(np.repeat(v[:,None],W,1)))
def misch(oben,foto,top,weg):
    c=Image.new('RGB',(W,H)); c.paste(oben,(0,0)); v=np.clip(np.arange(foto.height)/weg,0,1); v=v*v*(3-2*v)
    c.paste(foto,(0,top),Image.fromarray(np.repeat((v*255).astype(np.uint8)[:,None],W,1))); return c
def passt(a,ref):
    a=np.asarray(a).astype(np.float32); r=np.asarray(ref).astype(np.float32).reshape(-1,3); q=a.reshape(-1,3)
    return Image.fromarray(np.clip((a-q.mean(0))/(q.std(0)+1)*r.std(0)*.95+r.mean(0),0,255).astype(np.uint8))
def rooftop():
    n='rooftop-gruppe'; im=lade(n); box=(235,0,1600,1200); f=sk(im.crop(box),W); top=H-f.height
    himmel=lade('rooftop-vier').crop((0,0,1200,590)); hh=top+170; w2=round(1200*hh/590); himmel=himmel.resize((w2,hh),Image.LANCZOS).crop(((w2-W)//2,0,(w2-W)//2+W,hh))
    himmel=passt(himmel,f.crop((0,0,760,190))); c=misch(himmel,f,top,170); unten(c,f,top+f.height); schatten(c,1560,1920,.35)
    m=Image.new('L',(W,H)); m.paste(sk(maske(n,'human','isnet').crop(box),W),(0,top)); return c,m
def vier():
    n='rooftop-vier'; im=lade(n); b=(150,0,1050,1600); c=im.crop(b).resize((W,H),Image.LANCZOS); m=maske(n,'human','isnet').crop(b).resize((W,H),Image.LANCZOS); schatten(c,1450,1920,.5); return c,m
def wandern():
    n='wandern-selfie-wald'; im=lade(n); f=sk(im,W); M=sk(maske(n,'human','isnet'),W); top=H-f.height
    hh=top+235; k=lade('wandern-gruppe-ausblick').crop((0,0,1200,570)); w2=round(1200*hh/570); k=k.resize((w2,hh),Image.LANCZOS); x0=int(w2*.16); k=k.crop((x0,0,x0+W,hh))
    k=k.filter(ImageFilter.UnsharpMask(3,90,2)); k=ImageEnhance.Brightness(ImageEnhance.Contrast(k).enhance(.86)).enhance(1.06)
    c=misch(k,f,top,235)
    # Koepfe bleiben voll deckend
    c.paste(f,(0,top),M); unten(c,f,top+f.height); schatten(c,1600,1920,.35)
    m=Image.new('L',(W,H)); m.paste(M,(0,top)); return c,m
def cafe():
    n='weekend-starter-tisch'; im=lade(n); a=np.asarray(im).copy(); q=a[138:268,786:854].astype(int); hell=((q.max(2)>82)&((q.max(2)-q.min(2))<60)).astype(np.uint8); hell[78:,:12]=0; hell=cv2.dilate(hell,np.ones((5,5),np.uint8)); hell[78:,:12]=0; al=cv2.GaussianBlur(hell.astype(np.float32),(0,0),1)[...,None]; a[138:268,786:854]=(q*(1-al)+np.array([50,38,36])*al).astype(np.uint8); im=Image.fromarray(a)
    f=sk(im,W); top=H-f.height; M=sk(maske(n,'human','isnet'),W)
    st=f.crop((0,0,W,92)).resize((W,400),Image.BICUBIC); t=Image.new('RGB',(W,top+120)); t.paste(f.crop((0,0,W,120)),(0,top)); y=top; k=0
    while y>0: y-=400; t.paste(ImageOps.flip(st) if k%2==0 else st,(0,y)); k+=1
    c=misch(t,f,top,120); schatten(c,1560,1920,.35)
    m=Image.new('L',(W,H)); m.paste(M,(0,top)); return c,m
def gross(t):
    s=520
    while AN(s).getlength(t)>985: s-=4
    return s
def titel(c,m,z,basis,dy=0,a=1.):
    """Schrift hinter den Leuten"""
    s2=gross(z[1]); s2=min(s2,300); s1=min(gross(z[0]),round(s2*.92)); L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    b2=basis+dy; h2=AN(s2).getbbox('E',anchor='ls'); b1=b2+h2[1]-(34 if 'Ü' not in z[1] else 78)
    d.text((48,b1),z[0],font=AN(s1),fill=WH,anchor='ls'); d.text((48,b2),z[1],font=AN(s2),fill=GOLD,anchor='ls')
    al=L.getchannel('A'); sh=al.filter(ImageFilter.GaussianBlur(22)).point(lambda v:int(v*.6)); frei=ImageOps.invert(m)
    from PIL import ImageChops as X
    o=c.copy(); o.paste((0,0,0),(0,0),X.multiply(sh,frei)); L.putalpha(X.multiply(al,frei)); o.paste(L,(0,0),L); o.paste(logo,(50,120),logo); return o
def ende(c):
    o=c.copy(); v=Image.new('L',(W,H)); ImageDraw.Draw(v).rectangle((0,-200,W,940),fill=135); o.paste((10,7,5),(0,0),v.filter(ImageFilter.GaussianBlur(70))); d=ImageDraw.Draw(o)
    d.text((52,440),'JEDEN FREITAG · 20 UHR',font=O(60),fill=GOLD,anchor='ls'); s=gross('KOMM EINFACH MIT.')
    d.text((48,680),'KOMM EINFACH MIT.',font=AN(s),fill=WH,anchor='ls'); d.text((52,765),'Du musst niemanden kennen.',font=F(54),fill=WH,anchor='ls')
    d.rounded_rectangle((50,820,1030,950),64,fill=GOLD); d.text((540,885),'Kostenlos in die WhatsApp-Gruppe',font=F(48),fill=K,anchor='mm'); o.paste(logo,(50,120),logo); return o
if __name__=='__main__':
    SZ={'r':rooftop(),'v':vier(),'w':wandern(),'c':cafe()}
    for stadt,out in (('BIELEFELD','pb'),('MÜNSTER','pm')):
        os.makedirs(out,exist_ok=True); zeit=[(0,'r',('NEU IN',stadt+'?'),1085),(28,'v',('NEUE','LEUTE.'),790),(55,'w',('ECHTE','ERLEBNISSE.'),1215)]
        for i,(a,k,z,b) in enumerate(zeit):
            e=(zeit+[(80,)])[i+1][0]
            for f in range(a,e):
                q=f-a; dy=0 if a==0 or q>=6 else int(120*(1-q/6)**3)
                if q>6 or (a==0 and q>0): bild.save(f'{out}/{f:04d}.jpg',quality=95); continue
                bild=titel(*SZ[k],z,b,dy); bild.save(f'{out}/{f:04d}.jpg',quality=95)
        bild=ende(SZ['c'][0])
        for f in range(80,143): bild.save(f'{out}/{f:04d}.jpg',quality=95)
