#!/usr/bin/env python3
"""
Inicio del perfil: computadora isometrica que carga los proyectos desde disquetes.
Es contenido fijo, asi que el GIF vive en assets/hero.gif (no lo genera la Action).
Para cambiar proyectos o textos: editar PR y correr  python computer.py
"""
import os
import math, sys, textwrap
import numpy as np, cairocffi as cairo
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.pens.cairoPen import CairoPen
W,H=840,556; MS=80; K=30.0; OX,OY=588,258; C3=.8660254
hx=lambda s:tuple(int(s[i:i+2],16)/255 for i in(1,3,5))
INK,PAPER,RED,BLUE,BL,ASH,DIM=map(hx,('#0E0E0E','#EDEBE6','#C8361D','#6F8FCB','#B4C8EA','#BDBAB3','#8B8F9A'))
NAVY=hx('#101A33')
PR=[("CarMora","Workshop management system (monorepo) for an industrial mechanical workshop.","NestJS · Prisma · PostgreSQL · Expo",BLUE),
    ("CarMora Seals","Hydraulic seals & John Deere parts distributor app.","Expo · React Native · Supabase",RED),
    ("Kuntur","Experimental engine, written in Rust, that turns drone photos into geospatial products.","Rust · Geospatial · Voxumbra",BL),
    ("ServFacGmail","Gmail invoice scanner for SRI Ecuador e-invoices, with Gemini as fallback.","NestJS · Gmail API · Gemini",PAPER)]
AN=TTFont(os.path.join(os.path.dirname(os.path.abspath(__file__)),'Anton-subset.ttf')); GS=AN.getGlyphSet(); CM=AN.getBestCmap(); UPM=AN['head'].unitsPerEm
def anton(c,x,y,s,size,col):
    k=size/UPM; c.set_source_rgb(*col)
    for ch in s:
        g=CM.get(ord(ch))
        if not g: x+=size*.25; continue
        c.save(); c.translate(x,y); c.scale(k,-k); c.new_path(); GS[g].draw(CairoPen(GS,c)); c.restore(); c.fill(); x+=GS[g].width*k
    return x
def mono(c,x,y,s,size,col,bold=False):
    c.select_font_face('DejaVu Sans Mono',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size); c.set_source_rgb(*col); c.move_to(x,y); c.show_text(s)
def P(x,y,z=0): return OX+(x-y)*C3*K, OY+(x+y)*.5*K-z*K
def mul(c,m): return tuple(min(1,v*m) for v in c)
def poly(c,p,col):
    c.new_path(); [c.line_to(*q) for q in p]; c.close_path(); c.set_source_rgb(*col); c.fill_preserve(); c.set_line_width(.7); c.stroke()
def box(c,x0,x1,y0,y1,z0,z1,col,l=.78,r=.5):
    poly(c,[P(x0,y1,z0),P(x1,y1,z0),P(x1,y1,z1),P(x0,y1,z1)],mul(col,l))
    poly(c,[P(x1,y1,z0),P(x1,y0,z0),P(x1,y0,z1),P(x1,y1,z1)],mul(col,r))
    poly(c,[P(x0,y0,z1),P(x1,y0,z1),P(x1,y1,z1),P(x0,y1,z1)],col)
def front(c,x0,x1,y,z0,z1,col): poly(c,[P(x0,y,z0),P(x1,y,z0),P(x1,y,z1),P(x0,y,z1)],col)
def top(c,x0,x1,y0,y1,z,col): poly(c,[P(x0,y0,z),P(x1,y0,z),P(x1,y1,z),P(x0,y1,z)],col)
ease=lambda t:(lambda u:u*u*(3-2*u))(min(1,max(0,t)))
# ---------- linea de tiempo
S1=40; PJ=36; S2=22; OFF=6; ON=6; TY=18
T0=S1; TP=T0+4*PJ; TG=TP+S2; TOFF=TG+OFF; TON=TOFF+ON; F=TON+TY+10
SX0,SX1,SZ0,SZ1=.75,7.25,3.15,7.55; SW,SH=(SX1-SX0)*K,(SZ1-SZ0)*K   # pantalla 195 x 132
def face(c,f,op=1,glitch=False):
    c.set_source_rgb(*PAPER); c.rectangle(0,0,SW,SH); c.fill()
    q=5.0; cx=SW/2; rng=np.random.default_rng(f)
    look=int(round(1.6*math.sin(f/9))); blink=(f%37) in (20,21)
    def px(i,j,col,w=1,h=1):
        dx=0
        if glitch and (j//3+f)%4==0: dx=int(rng.integers(-3,4))
        c.set_source_rgb(*col); c.rectangle(cx+(i+dx)*q,j*q,w*q+.3,h*q+.3); c.fill()
    L=["  ######## ","###########","###########","###########"," ##########","   ####### "]; R=[" ######  ","#########","#########","#########","######## ","  ####   "]
    for e,ox,oy in ((L,-14,3),(R,3,4)):
        for j,row in enumerate(e):
            if blink and j!=3: continue
            for i,ch in enumerate(row):
                if ch=='#': px(ox+i+look,oy+j,INK)
    n=13
    for i in range(-n,n+1):
        t=i/n; tp=12.4+2.6*(1-t*t)-1.4*t; bt=tp+1.2+op*8.2*max(0,1-t*t)**.55
        a,b=int(round(tp)),int(round(bt)); mid=(a+b)//2
        for j in range(a,b+1):
            edge=j in(a,b) or abs(i)>=n-1; gap=(i%4==0) or j==mid
            px(i-.5,j,INK if edge or gap else hx('#A7A7A5'))
def icon(c,k,x,y,col,spin=0):
    c.save(); c.translate(x,y); c.set_source_rgb(*col); c.set_line_width(5)
    if k==0:                       # engranaje
        for a in range(8):
            c.save(); c.rotate(a*math.pi/4+spin); c.rectangle(-4.5,-24,9,10); c.fill(); c.restore()
        c.arc(0,0,13.5,0,7); c.set_line_width(9); c.stroke()
    elif k==1:                     # sello hidraulico
        c.arc(0,0,20,0,7); c.set_line_width(7); c.stroke(); c.arc(0,0,10,0,7); c.set_line_width(4); c.stroke()
    elif k==2:                     # condor
        c.set_source_rgb(*mul(BLUE,.8))   # engranaje detras
        for a in range(10):
            c.save(); c.rotate(a*math.pi/5+spin); c.rectangle(-5,-34,10,10); c.fill(); c.restore()
        c.arc(0,0,23.5,0,7); c.set_line_width(8); c.stroke(); c.scale(.84,.84)
        R=[(0,-9),(5,-12),(16,-17),(30,-19),(44,-14),(38,-12),(43,-8),(35,-7),(39,-2),(30,-2),(32,4),(22,2),(12,5),(7,8),(8,19),(0,15)]
        c.new_path(); [c.line_to(*p) for p in R]; [c.line_to(-x,y_) for x,y_ in R[::-1]]; c.close_path(); c.set_source_rgb(*NAVY); c.set_line_width(5); c.stroke_preserve(); c.set_source_rgb(*col); c.fill()
        c.set_source_rgb(*PAPER); c.arc(0,-11,4.6,0,7); c.fill(); c.set_source_rgb(*RED); c.arc(0,-16,3.6,0,7); c.fill()
    else:                          # sobre
        c.rectangle(-27,-18,54,36); c.stroke(); c.move_to(-27,-17); c.line_to(0,5); c.line_to(27,-17); c.stroke()
    c.restore()
def screen(c,f):
    c.save(); x,y=P(SX0,6.0,SZ1); c.transform(cairo.Matrix(C3,.5,0,1,x,y)); c.rectangle(0,0,SW,SH); c.clip()
    c.set_source_rgb(*NAVY); c.paint()
    if f<S1: face(c,f)
    elif f<TP:
        k,u=divmod(f-T0,PJ)
        if u<9: face(c,f,1-ease(u/6)*.9)
        elif u<13:
            mono(c,14,26,'> load A:',13,BL); c.set_source_rgb(*BL); c.rectangle(14,40,(SW-28)*(u-8)/4,10); c.fill()
        else:
            n,_,st,col=PR[k]; icon(c,k,SW/2,43,col,(u-13)*.07); sz=27
            w=sum(GS[CM[ord(ch)]].width if ord(ch) in CM else UPM*.25 for ch in n)*sz/UPM
            anton(c,(SW-w)/2,103,n,sz,PAPER); mono(c,SW/2-len('running')*3.3-6,122,'running',11,ASH)
            if f%6<4: c.set_source_rgb(*RED); c.rectangle(SW/2+23,113,7,9); c.fill()
    elif f<TG: face(c,f,ease((f-TP)/5)*.9+.1,glitch=f-TP<6)
    elif f<TOFF:
        u=(f-TG)/OFF; c.set_source_rgb(*hx('#05070D')); c.paint(); c.set_source_rgb(*PAPER); h=SH*(1-u)**3; w=SW*(1 if u<.6 else max(.04,1-(u-.6)/.4)); c.rectangle((SW-w)/2,(SH-h)/2,w,max(2,h)); c.fill()
    elif f<TON: c.set_source_rgb(*hx('#05070D')); c.paint()
    else:
        u=f-TON; L=['MORA BIOS 00','memory ... ok','4 disks found','> noface-00']
        n=int(u*3); y=26
        for l in L:
            mono(c,14,y,l[:max(0,n)],13,PAPER if l[0]=='>' else BL); n-=len(l); y+=23
            if n<0: break
    c.set_source_rgba(0,0,0,.10)
    for j in range(0,int(SH),4): c.rectangle(0,j,SW,1.2)
    c.fill(); c.restore()
D=1.55; HOME=[(-4.3,6.5),(-2.4,6.5),(-4.3,8.4),(-2.4,8.4)]; SLX,SLZ=5.55,1.05
def floppy(c,x,y,z,col,clip=None):
    y0=y if clip is None else max(y,clip); y1=y+D
    if y1<=y0+.02: return
    box(c,x,x+D,y0,y1,z,z+.13,col)
    if y0<y+.1: top(c,x+.35,x+1.2,y+.02,y+.5,z+.13,mul(ASH,.95)); top(c,x+.8,x+1.0,y+.08,y+.42,z+.13,mul(ASH,.45))
    a=max(y0,y+.72)
    if y1-.08>a: top(c,x+.22,x+1.33,a,y1-.06,z+.13,INK if col==PAPER else PAPER)
def pos(k,f):
    """posicion del disquete k; None = dentro"""
    h=HOME[k]; s=T0+k*PJ; u=f-s
    a=(h[0],h[1],.16); b=(SLX,6.9,SLZ)
    def fly(p,q,t):
        t=ease(t); return tuple(p[i]+(q[i]-p[i])*t for i in range(3))[:2]+(p[2]+(q[2]-p[2])*t+2.6*math.sin(math.pi*t),)
    if 0<=u<8: return fly(a,b,u/8),False
    if 8<=u<11: return (SLX,6.9-(6.9-4.3)*(u-7)/3,SLZ),True
    if 11<=u<PJ-3: return None,True
    if PJ-3<=u<PJ: return (SLX,4.3+2.6*(u-PJ+4)/3,SLZ),True
    if PJ<=u<PJ+8: return fly(b,a,(u-PJ+1)/8),False
    return a,False
def frame(f):
    s=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(s); c.set_source_rgb(*INK); c.paint()
    # bases
    SL=hx('#1C2438'); box(c,-.7,8.7,-.5,10.1,-.45,0,SL); box(c,-4.9,-1,5.9,10.1,-.45,0,SL)
    sh=mul(SL,.55); top(c,0,8.45,.3,6.4,0,sh); top(c,.5,6.3,7.5,9.9,0,sh)
    act=(f-T0)%PJ if T0<=f<TP else -1
    # CPU
    box(c,0,8,0,6,.12,2,BLUE); front(c,.25,7.75,6,.35,1.8,mul(BLUE,.66))
    front(c,5.2,7.5,6,.75,1.5,mul(BLUE,.42)); front(c,5.4,7.3,6,1.0,1.22,INK)
    front(c,5.4,5.6,6,.83,.93,RED if 8<=act<16 and f%2 else mul(RED,.35))
    for i in range(5): front(c,.55+i*.28,.67+i*.28,6,.6,1.55,mul(BLUE,.42))
    # corbata
    poly(c,[P(3.35,6,1.8),P(4.05,6,1.8),P(3.9,6,1.5),P(3.5,6,1.5)],mul(RED,.72)); poly(c,[P(3.5,6,1.5),P(3.9,6,1.5),P(4.15,6,.62),P(3.7,6,.3),P(3.25,6,.62)],RED)
    # monitor
    box(c,2.2,5.8,1.5,4.8,2,2.35,mul(BLUE,.6)); box(c,.15,7.85,.3,6,2.35,8.2,BLUE)
    for i in range(7): poly(c,[P(7.85,1+i*.42,5.2),P(7.85,1.2+i*.42,5.2),P(7.85,1.2+i*.42,7.5),P(7.85,1+i*.42,7.5)],mul(BLUE,.3))
    front(c,.45,7.55,6,2.9,7.9,mul(BLUE,.42)); front(c,7.0,7.25,6,2.52,2.72,RED if not TG<=f<TON else mul(RED,.3)); screen(c,f)
    # disquete entrando (detras del teclado)
    late=[]
    for k in range(4):
        p,inn=pos(k,f)
        if p is None: continue
        if inn: floppy(c,*p,PR[k][3],clip=6.0)
        else: late.append((p,k))
    # teclado y mouse
    box(c,.4,6.2,7.4,9.7,.02,.35,BL); rng=np.random.default_rng(f//2); hot=set(rng.integers(0,40,3)) if f>=TON or 8<=act<13 else set()
    for r in range(4):
        for i in range(10):
            dn=(r*10+i) in hot; x=.6+i*.545; y=7.58+r*.52
            box(c,x,x+.44,y,y+.4,.35,.42 if dn else .55,RED if (r,i)==(0,9) else (BLUE if dn else PAPER))
    box(c,6.95,7.8,7.7,9.1,.02,.38,PAPER); top(c,7.35,7.41,7.7,8.3,.385,mul(PAPER,.5))
    for p,k in sorted(late,key=lambda q:(q[0][2]>.2,q[0][0]+q[0][1])): floppy(c,*p,PR[k][3])
    # texto
    x=anton(c,32,112,'noface',84,PAPER); anton(c,x+3,112,'-00',84,RED)
    k,u=divmod(f-T0,PJ) if T0<=f<TP else (-1,0)
    if k>=0 and 4<=u<PJ-1:
        n,d,st,col=PR[k]; anton(c,34,172,n,30,col)
        y=200
        for l in textwrap.wrap(d,41): mono(c,34,y,l,13.5,PAPER); y+=20
        mono(c,34,y+4,st,12,DIM)
    elif k<0: 
        mono(c,34,160,"Hey, I'm Kevin",17,PAPER); mono(c,34,186,'Full-stack developer',13.5,ASH); mono(c,34,206,'Building the MORA ecosystem',13.5,ASH); mono(c,34,226,'Cuenca, Ecuador',13.5,ASH)
    return Image.frombuffer('RGBA',(W,H),bytes(s.get_data()),'raw','BGRA',0,1).convert('RGB')
if __name__=='__main__':
    if len(sys.argv)>1:
        ims=[frame(int(a)) for a in sys.argv[1:]]; n=len(ims); o=Image.new('RGB',(W*2+10,(H+10)*((n+1)//2)),(90,90,90))
        for i,m in enumerate(ims): o.paste(m,((i%2)*(W+10),(i//2)*(H+10)))
        o.save('pc_chk.png')
    else:
        fr=[frame(f) for f in range(F)]; mix=Image.new('RGB',(W,H*3)); [mix.paste(fr[i],(0,H*j)) for j,i in enumerate((5,T0+20,T0+PJ+22))]
        pal=mix.quantize(96,dither=Image.Dither.NONE); q=[i.quantize(palette=pal,dither=Image.Dither.NONE) for i in fr]
        q[0].save(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','hero.gif'),save_all=True,append_images=q[1:],duration=MS,loop=0,optimize=True); print(F,F*MS/1000)
