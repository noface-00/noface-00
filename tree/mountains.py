#!/usr/bin/env python3
"""
Montanas isometricas de contribuciones: una columna por dia del ultimo año.
La mascota se clava en la cima del dia con mas actividad (si hay empate, el mas reciente).

Uso:
  python mountains.py --out scene.gif            # datos reales (GITHUB_TOKEN)
  python mountains.py --demo --out scene.gif     # datos falsos, sin red
"""
import math, os
import datetime as dt
import numpy as np, cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont
from render import load_activity, load_font
W,H=840,724; MS=80; GROW,HOLD,SINK=34,52,14; F=GROW+HOLD+SINK
CX,CY=13.0,7.5; X0,Y0=121,246
HERE=os.path.dirname(os.path.abspath(__file__))
ANTON=os.path.join(HERE,"Anton-subset.ttf")
INK=(14,14,14); PAPER=(237,235,230); RED=(200,54,29)
rng=np.random.default_rng(11); HMAX=104


def setup(daily, today=None):
    """Prepara el relieve. daily: contribuciones por dia, de la mas vieja a la mas reciente (hoy)."""
    global cal,WK,start,total,mx,hgt,LAY,PK
    today=today or dt.datetime.now(dt.timezone.utc).date()
    daily=list(daily)[-364:]; first=today-dt.timedelta(days=len(daily)-1)
    lead=(first.weekday()+1)%7; start=first-dt.timedelta(days=lead)     # semanas de domingo a sabado
    WK=math.ceil((lead+len(daily))/7)
    cal=np.full(WK*7,-1.0); cal[lead:lead+len(daily)]=daily; cal=cal.reshape(WK,7)   # -1 = fuera de rango
    total=int(sum(daily)); mx=max(1,int(max(daily)))
    top=min(HMAX,mx*12)
    # con dias muy por encima del resto se comprime la escala para que no aplasten a los demas
    hgt=top*(np.clip(cal,0,None)/mx)**(.65 if mx>14 else 1)
    LAY=max(5.5,top/mx)
    PK=max(((w,d) for w in range(WK) for d in range(7)),key=lambda p:(cal[p],p))


BANDS=[(0,(38,58,112)),(.18,(62,92,165)),(.38,(111,143,203)),(.62,(176,197,233)),(.8,(242,241,237))]
REDS=[(0,(84,22,14)),(.18,(132,34,20)),(.38,(200,54,29)),(.62,(228,120,98)),(.8,(246,226,220))]
def band(h,b):
    c=b[0][1]
    for t,k in b:
        if h>=t-1e-6: c=k
    return c
def ease(t): t=min(1,max(0,t)); return 1-(1-t)**3
def iso(w,d,z=0): return X0+(w-d)*CX, Y0+(w+d)*CY-z
def poly(c,p,col,m=1):
    c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path()
    c.set_source_rgb(*[min(1,v*m/255) for v in col]); c.fill_preserve(); c.set_line_width(.5); c.stroke()
# mascota dentro de un disco
R_=60; PIN=16
disc=Image.open(os.path.join(HERE,"mascot-disc.png")).convert("RGBA")
def surf(im):
    a=np.asarray(im).astype(np.uint16); al=a[...,3:]; rgb=(a[...,:3]*al//255)
    return cairo.ImageSurface.create_for_data(bytearray(np.dstack([rgb[...,2],rgb[...,1],rgb[...,0],al[...,0]]).astype(np.uint8).tobytes()),cairo.FORMAT_ARGB32,im.width,im.height)
DS=surf(disc)
f12=load_font(13); f11=load_font(11); big=ImageFont.truetype(ANTON,62)
stars=[(rng.integers(0,W),rng.integers(0,330),rng.random()*6) for _ in range(60)]
MES='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
def frame(f):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(s); c.set_source_rgb(*[v/255 for v in INK]); c.paint()
    for x,y,p in stars:
        v=.25+.18*math.sin(2*math.pi*f/F*3+p); c.set_source_rgb(v,v,v*1.1); c.rectangle(int(x),int(y),2,2); c.fill()
    shown=0; sweep=(f-GROW)/HOLD*(WK+16)-8
    # losa
    b=10; A,B,C,D=iso(0,0),iso(WK,0),iso(WK,7),iso(0,7)
    poly(c,[D,C,(C[0],C[1]+b),(D[0],D[1]+b)],(30,38,62)); poly(c,[C,B,(B[0],B[1]+b),(C[0],C[1]+b)],(20,26,44))
    for k in range(WK+6):
        for d in range(7):
            w=k-d
            if not 0<=w<WK: continue
            if f<GROW: g=ease((f-w*.42)/11)
            elif f<GROW+HOLD: g=1
            else: g=1-ease((f-GROW-HOLD-w*.06)/10)
            if cal[w,d]<0: continue
            shown+=cal[w,d]*g; h=hgt[w,d]*g; pal=REDS if w>=WK-4 else BANDS
            lit=1+.28*max(0,1-abs(w-sweep)/4) if GROW<=f<GROW+HOLD else 1
            e=.06; P=lambda a,b_,z:iso(w+a,d+b_,z)
            if h<.5:
                poly(c,[P(e,e,0),P(1-e,e,0),P(1-e,1-e,0),P(e,1-e,0)],(54,24,20) if w>=WK-4 else (27,33,52)); continue
            z=0
            while z<h-.01:          # estratos
                z2=min(h,z+LAY); col=band(z/104,pal)
                poly(c,[P(e,1-e,z),P(1-e,1-e,z),P(1-e,1-e,z2-.8),P(e,1-e,z2-.8)],col,.74*lit)
                poly(c,[P(1-e,1-e,z),P(1-e,e,z),P(1-e,e,z2-.8),P(1-e,1-e,z2-.8)],col,.48*lit); z=z2
            poly(c,[P(e,e,h),P(1-e,e,h),P(1-e,1-e,h),P(e,1-e,h)],band(max(0,h-LAY)/104,pal),1.0*lit)
    # la mascota, clavada en la cima del dia record
    w,d=PK
    if f<GROW: g=ease((f-w*.42)/11)
    elif f<GROW+HOLD: g=1
    else: g=1-ease((f-GROW-HOLD-w*.06)/10)
    if g>.02 and total>0:
        k=min(1,g*1.15); r_=R_*k; tx,ty=iso(w+.5,d+.5,hgt[PK]*g)
        bob=2.5*math.sin(2*math.pi*f/F*4)*(1 if GROW<=f<GROW+HOLD else 0)
        ty-=3+max(0,bob); mx_=min(W-r_-8,max(r_+8,tx)); my=ty-PIN*k-r_
        c.set_source_rgb(*[v/255 for v in PAPER]); c.move_to(tx,ty); c.line_to(mx_-15*k,my+r_*.94); c.line_to(mx_+15*k,my+r_*.94); c.close_path(); c.fill()
        c.arc(mx_,my,r_+4*k,0,2*math.pi); c.fill()
        c.save(); c.translate(mx_-r_,my-r_); c.scale(k/3,k/3); c.set_source_surface(DS,0,0); c.get_source().set_filter(cairo.FILTER_BEST); c.paint(); c.restore()
    im=Image.frombuffer('RGBA',(W,H),bytes(s.get_data()),'raw','BGRA',0,1).convert('RGB'); dr=ImageDraw.Draw(im)
    for w in range(WK):                     # mes en la primera semana completa de cada uno
        a_=start+dt.timedelta(days=7*w)
        if a_.day<=7 and w<WK-1: x,y=iso(w+1,7); dr.text((x-22,y+17),MES[a_.month-1],font=f11,fill=(140,146,162))
    def rt(y,t,f_,col): dr.text((W-32-dr.textlength(t,font=f_),y),t,font=f_,fill=col)
    G=(189,186,179); day=start+dt.timedelta(days=PK[0]*7+PK[1])
    rt(26,str(int(round(shown))),big,PAPER); rt(110,'contributions in the last year',f12,G)
    rt(134,f'best day: {int(cal[PK])} · {MES[day.month-1]} {day.day}',f12,G)
    dr.rectangle((32,H-42,42,H-32),fill=RED); dr.text((50,H-45),'last 4 weeks',font=f12,fill=G)
    return im
def render(activity,out):
    """activity: {cuenta: [contribuciones por dia]} (como en render.py); se suman todas las cuentas."""
    setup(np.sum([v for v in activity.values()],axis=0))
    fr=[frame(f) for f in range(F)]; pal=fr[GROW+20].quantize(128,dither=Image.Dither.NONE)
    q=[i.quantize(palette=pal,dither=Image.Dither.NONE) for i in fr]
    q[0].save(out,save_all=True,append_images=q[1:],duration=MS,loop=0,optimize=True)
    print(f"OK {out} {os.path.getsize(out)/1e6:.2f} MB | contribuciones={total} record={mx}")


if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser(); ap.add_argument("--accounts",default=os.environ.get("ACCOUNTS","noface-00"))
    ap.add_argument("--demo",action="store_true"); ap.add_argument("--out",default="scene.gif"); a=ap.parse_args()
    render(load_activity([x.strip() for x in a.accounts.split(",") if x.strip()][:5],364,a.demo),a.out)
