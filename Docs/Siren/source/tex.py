from PIL import Image, ImageDraw, ImageFilter
import math
S=2
SK=(240,205,180)
def face(name,brow=(0,0),lid=.0,mouth='neutral',squint=0,look=(0,0)):
    W,H=1200*S,1400*S
    im=Image.new('RGB',(W,H),SK)
    P=lambda x,z:(W/2+x/.6*W, H/2-z/.7*H)
    def ell(d,x,z,rx,rz,c): d.ellipse([*P(x-rx,z+rz),*P(x+rx,z-rz)],fill=c)
    bl=Image.new('L',(W//8,H//8),0);b=ImageDraw.Draw(bl)
    for s in(-1,1):
        cx,cz=P(s*.15,-.1);b.ellipse([(cx-110*S)/8,(cz-60*S)/8,(cx+110*S)/8,(cz+60*S)/8],fill=95)
    bl=bl.filter(ImageFilter.GaussianBlur(9)).resize((W,H))
    im.paste((226,140,118),(0,0,W,H),bl)
    d=ImageDraw.Draw(im); INK=(58,30,26)
    def curve(pts,w0,w1,w2,col):
        # quadratic bezier with varying width
        a,b_,c=pts
        for i in range(161):
            t=i/160; x=(1-t)**2*a[0]+2*t*(1-t)*b_[0]+t*t*c[0]; z=(1-t)**2*a[1]+2*t*(1-t)*b_[1]+t*t*c[1]
            w=(w0*(1-t)+w1*t) if w1 is not None else w0
            w=(1-t)**2*w0+2*t*(1-t)*w1+t*t*w2
            q=P(x,z); r=w/.6*W/2; d.ellipse([q[0]-r,q[1]-r,q[0]+r,q[1]+r],fill=col)
    for s in(-1,1):
        ex,ez=s*.112,-.015; hw=.062; up=.05*(1-lid); dn=.032*(1-squint)
        X=lambda t: ex+s*(-hw+2*hw*t)           # inner->outer
        top=lambda t: ez-.008+.016*t+up*math.sin(math.pi*t)**.75
        bot=lambda t: ez-.008+.016*t-dn*math.sin(math.pi*t)**.9
        poly=[P(X(i/50),top(i/50)) for i in range(51)]+[P(X(i/50),bot(i/50)) for i in range(50,-1,-1)]
        m=Image.new('L',(W,H),0);ImageDraw.Draw(m).polygon(poly,fill=255)
        eye=Image.new('RGB',(W,H),(250,246,238));e=ImageDraw.Draw(eye)
        ix,iz=ex+look[0],ez+.008+look[1]
        ell(e,ix,iz,.038,.043,(16,70,62)); ell(e,ix,iz-.004,.032,.036,(38,140,118)); ell(e,ix,iz-.014,.022,.02,(110,196,160)); ell(e,ix,iz,.016,.019,(18,28,30))
        for i in range(51): pass
        ell(e,ix+.013,iz+.018,.01,.011,(255,255,255))
        if lid<.9: im.paste(eye,(0,0),m)
        d=ImageDraw.Draw(im)
        for i in range(201):
            t=i/200; r=(.006+.008*t)/.6*W/2; q=P(X(t),top(t)); d.ellipse([q[0]-r,q[1]-r,q[0]+r,q[1]+r],fill=INK)
            r=.003/.6*W/2; q=P(X(t),bot(t)); d.ellipse([q[0]-r,q[1]-r,q[0]+r,q[1]+r],fill=(150,90,74))
        curve([(X(1),top(1)),(ex+s*(hw+.012),top(1)+.004),(ex+s*(hw+.024),top(1)+.02)],.014,.009,.003,INK)
        curve([(ex-s*.045,ez+up+.012),(ex,ez+up+.035),(ex+s*.055,ez+up+.012)],.002,.005,.002,(186,122,98))
        bi,bo=brow
        curve([(ex-s*.062,ez+.085+bi),(ex,ez+.118+(bi+bo)/2),(ex+s*.078,ez+.083+bo)],.017,.015,.004,(138,62,34))
    # nose hint
    curve([(-.016,-.106),(0,-.113),(.016,-.106)],.003,.005,.003,(196,126,102))
    L=(188,72,66);LD=(120,38,40); mz=-.172
    if mouth=='grin':
        w=.062; pts=[P(-w+2*w*i/40,mz+.02-.004*math.sin(math.pi*i/40)) for i in range(41)]+[P(w-2*w*i/40,mz+.02-.062*math.sin(math.pi*i/40)**.8) for i in range(41)]
        d.polygon(pts,fill=(92,24,30)); d.line(pts+pts[:2],fill=L,width=int(.011/.6*W),joint='curve'); d.rectangle([*P(-.044,mz+.013),*P(.044,mz+.001)],fill=(250,244,236))
    elif mouth in('neutral','smile','sad'):
        k={'neutral':.002,'smile':.02,'sad':-.016}[mouth]; w=.05 if mouth!='smile' else .06
        up=[(-w,mz+k),(-.012,mz+.017),(0,mz+.011),(.012,mz+.017),(w,mz+k)]
        n=40; pts=[]
        cen=lambda x: mz+k*(abs(x)/w)**2
        for i in range(n+1):
            x=-w+2*w*i/n; u=1-abs(x)/w; pts.append(P(x,cen(x)+.017*u**.7-(.005*math.exp(-(x/.008)**2))))
        for i in range(n,-1,-1):
            x=-w+2*w*i/n; u=1-(x/w)**2; pts.append(P(x,cen(x)-.02*u))
        d.polygon(pts,fill=L)
        for i in range(161):
            x=-w-.004+(2*w+.008)*i/160; q=P(x,cen(x)); r=.0028/.6*W; d.ellipse([q[0]-r,q[1]-r,q[0]+r,q[1]+r],fill=LD)
        ell(d,0,mz-.012+k*0,.014,.003,(222,124,112))
    else:
        rx,rz=(.036,.042) if mouth=='sing' else (.05,.026)
        cz=mz-.008
        ell(d,0,cz,rx+.011,rz+.011,L); ell(d,0,cz,rx,rz,(92,24,30))
        if mouth=='sing': ell(d,0,cz-.022,rx*.7,.014,(206,92,88))
        else: d.rectangle([*P(-.036,cz+.02),*P(.036,cz+.007)],fill=(250,244,236))
    im.resize((W//S,H//S),Image.LANCZOS).save(f'tex/face_{name}.png')
face('neutral',(0,0),.12,'neutral')
face('smile',(.006,.004),.18,'smile',squint=.45)
face('sing',(.014,.006),.3,'sing')
face('sad',(.026,-.012),.25,'sad',look=(0,-.008))
face('angry',(-.03,.02),.28,'angry',squint=.35)
face('excited',(.02,.016),-.12,'grin')
face('closed',(.004,0),.97,'neutral',squint=.75)
face('gentle',(.012,.004),.12,'smile',squint=.25)
face('blank',(0,0),.12,'neutral')
# scales: tileable u x v
def scales(fn,cols,edge,nx,ny,W,H,trim=False):
    s=2; im=Image.new('RGB',(W*s,H*s),cols[0]); d=ImageDraw.Draw(im)
    cw=W*s/nx; ch=H*s/ny
    for j in range(ny+2,-2,-1):   # lower rows first, upper overlap
        f=min(max(j/ny,0),1)
        for i in range(-1,nx+1):
            x=(i+(j%2)*.5)*cw; y=j*ch
            k=(i*7+j*13)%5/4
            c0=cols[0];c1=cols[1]
            g=max(0,(f-.45)/.55)
            c=[int((c0[q]*(1-g)+c1[q]*g)*(0.9+.2*k)) for q in range(3)]
            d.pieslice([x,y-ch*1.0,x+cw,y+ch*1.0],0,180,fill=edge)
            p=cw*.055
            d.pieslice([x+p,y-ch*.9,x+cw-p,y+ch*.9],0,180,fill=tuple(c))
            hl=tuple(min(255,int(v*1.22)+8) for v in c)
            d.arc([x+cw*.2,y-ch*.55,x+cw*.8,y+ch*.62],30,150,fill=hl,width=int(cw*.05))
    im.resize((W,H),Image.LANCZOS).save(fn)
scales('tex/scale.png',[(22,104,78),(24,128,122)],(10,58,48),22,34,2048,2800)
