import sys; sys.path.insert(0,'/home/user/siren2')
from poses import *
q=sys.argv[1]; R=O+'c_'
def group(i0,loc,s=1,rz=0):
    e=bpy.data.objects.new('E',None); bpy.context.collection.objects.link(e)
    for o in OBJ[i0:]: o.parent=e
    e.location=loc; e.scale=(s,)*3; e.rotation_euler=(0,0,math.radians(rz))
def sea(amp=1,name='sea',x0=0):
    n=240; X=np.linspace(-1,1,n); X=x0+40*np.sign(X)*abs(X)**2; Y=34-90*np.linspace(0,1,n)**2.2
    v=[(x,y,amp*(.045*math.sin(x*2.1+y*1.3)+.03*math.sin(y*3.7-x*1.1))*(1 if -9<y else 0)) for y in Y for x in X]
    f=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(n-1) for j in range(n-1)]
    COL['sea']=(58,150,156); mesh('sea',v,f,mat('sea',rough=.35),ol=0)
def rocks(L):
    for c,r,s in L: rock(c,r,s,1.0)
def emblem_cup(o,s):
    cup(o,s)
    # emblem patch on the front of the cup
    n=40; v=[];uv=[]; o=A(o,float)
    for i in range(n+1):
        for j in range(n+1):
            u=i/n*2-1; w=j/n*2-1; z=.60+w*.215; r=.30+.125*z/1.2+.018; a=u*.215/r; v.append(o+s*A([r*math.sin(a),-r*math.cos(a),z])); uv.append((i/n,j/n))
    f=[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(n) for j in range(n) if ((i+.5)/n*2-1)**2+((j+.5)/n*2-1)**2<.98]
    mesh('emblem',v,f,mat('emblem','emblem'),uv=uv,ol=0)
V=(1280,720)
_r=reset
def reset():
    _r(); pass
EL=lambda l,r:{-1:l,1:r}
REST=((.12,-.05,-.27),(.17,.05,-.52),(.2,.5,-.8))
AHEM=((.13,.20,-.06),(-.12,.33,.24),(-.5,.2,.8))
if q=='0':  # emblem source: the siren herself, two tails
    reset(); siren(spread=.75,tail=lambda s,u:(0,0,.75*u**2.4),arms=EL(((.22,.02,-.16),(.40,.1,-.36),(.6,.2,-.6)),((.22,.02,-.16),(.40,.1,-.36),(.6,.2,-.6)))); shoot(O+'emb.png',(0,0,1.55),0,0,2.7,900,900)
if q=='1':
    reset(); COL['table']=(190,142,96); mesh('table',[(-20,-9,0),(20,-9,0),(20,30,0),(-20,30,0)],[(0,1,2,3)],mat('table'),ol=0); emblem_cup((0,0,0),1.0)
    shoot(R+'1.png',(0,0,.62),0,10,1,*V,persp=(5.2,62))
if q=='2':  # looking straight down: ship / siren separately
    reset(); siren([(0,-1.0,0),(0,-.75,.03),(0,-.5,.02),(0,-.25,0),(.05,.1,0),(.0,.45,0),(-.08,.80,0)],arms=EL(((.10,.05,.27),(.02,.1,.52),(-.1,0,1)),((.20,.05,.20),(.38,.1,.36),(.5,0,.9))),front=(0,-.05,1),expr='excited',headrot=(-10,0,0)); group(0,(0,0,0),0.47,-62)
    shoot(R+'2s.png',(.55,1.42,0),0,89.5,4.3,*V)
    reset(); ship((0,0,0),4.3,14); shoot(R+'2b.png',(-.1,-.75,.2),0,76,4.9,*V)
if q=='3':
    reset(); siren(RISE,arms=EL(((.18,.12,-.16),(.06,.30,.06),(-.2,.1,1)),((.18,.12,-.16),(.06,.30,.06),(-.2,.1,1))),expr='excited',headrot=(-4,5,0)); clip(1.62); swirl((0,.0,1.60),.62); group(0,(-.75,0,-1.58),1)
    ship((1.7,-3.2+6.6,-.05),1.3,200) if 0 else None
    i=len(OBJ); ship((0,0,0),9.0,12); group(i,(4.6,9,-.6)); sea(); shoot(R+'3.png',(2.6,0,2.0),0,10,1,*V,persp=(16,50))
if q=='4':
    reset(); sit(arms=EL(REST,((.20,.12,.04),(.13,.10,.32),(-.4,-.1,.8))),expr='excited',headrot=(0,6,8)); rock((0,.02,.70),.45,3,1.0); group(0,(-.2,0,-.35)); swirl((-.2,-.1,.02),.95); rocks([((1.9,1.4,.0),.8,5),((-2.4,1.8,.0),.9,8)]); sea(); shoot(R+'4.png',(.1,0,1.12),18,8,1,*V,persp=(8.2,50))
if q=='5':
    reset(); sit(arms=EL(REST,AHEM),expr='closed',headrot=(2,-3,0)); rock((0,.02,.70),.45,3,1.0); group(0,(0,0,-.35)); rocks([((2.2,2.4,.0),.9,5)]); sea(); shoot(R+'5.png',(.0,0,1.72),10,3,1,*V,persp=(6.2,82))
if q=='6':
    reset(); sit(arms=EL(((.20,.16,.0),(.36,.36,.12),(.5,.7,.3)),((.20,.16,.0),(.36,.36,.12),(.5,.7,.3))),expr='sing',headrot=(-10,0,0)); rock((0,.02,.70),.45,3,1.0); group(0,(0,0,-.35))
    for x,y,s in((-.95,-.35,.42),(-1.4,.05,.42),(.95,-.35,.42),(1.4,.05,.42)): rock((x,y,.02),.33,int(x*10)%7,.75); emblem_cup((x,y,.22),s)
    i=len(OBJ); ship((0,0,0),8.8,12); group(i,(6.9,10,-.6)); sea(); shoot(R+'6.png',(3.1,0,1.9),0,10,1,*V,persp=(14.5,50))
if q=='7':
    reset(); wood=mat('wood')
    # ship side close-up
    v=[];f=[]
    for x in np.linspace(-4,4,60):
        for t in np.linspace(0,1,10): v.append((x,-.35+.28*t**2,.32-.75*t))
    f=[(i*10+j,i*10+j+1,(i+1)*10+j+1,(i+1)*10+j) for i in range(59) for j in range(9)]
    mesh('side',v,f,wood); tube('rail',[(-4,-.36,.34),(0,-.36,.34),(4,-.36,.34)],.05,mat('gold',rough=.3,metal=.35),f0=(0,0,1))
    for k,x in enumerate((-1.45,-.72,.82,1.55)): man((x,.15,.18),1.0,-14,True,False,k); tube('oar',[(x+.02,-.12,.60),(x-.03,-.7,.25),(x-.06,-1.3,-.12)],[.026,.026,.05],wood,f0=(1,0,0))
    tube('mast',[(.05,.75,0),(.05,.75,1.5),(.05,.75,3.4)],.075,wood,f0=(0,-1,0)); man((.05,.55,.62),1.0,0,False,True)
    i=len(OBJ); sit(arms=EL(((.20,.16,.0),(.36,.36,.12),(.5,.7,.3)),((.20,.16,.0),(.36,.36,.12),(.5,.7,.3))),expr='sing',headrot=(-10,0,0)); rock((0,.02,.60),.52,3,1.0); group(i,(-.62,4.6,.05),.55); sea(); shoot(R+'7.png',(.05,0,1.02),0,7,1,*V,persp=(6.2,58))
if q=='8':
    reset(); sit(arms=EL(((.11,.16,-.18),(-.02,.36,-.02),(-.6,.5,.4)),((.11,.16,-.18),(-.02,.36,-.02),(-.6,.5,.4))),expr='sad',headrot=(12,6,-14)); rock((0,.02,.70),.45,3,1.0)
    emblem_cup((.0,-.42,1.60),.24); group(0,(-.95,0,-.35),1,8)
    for x,y,s in((.05,-.4,.42),(.5,.0,.42)): rock((x,y,.02),.33,int(x*10)%7,.75); emblem_cup((x,y,.22),s)
    i=len(OBJ); ship((0,0,0),8.8,16); group(i,(9.5,24,-.6)); sea(); shoot(R+'8.png',(2.2,0,1.5),0,9,1,*V,persp=(11.5,50))
if q=='9':
    reset(); siren(SIT,arms=EL(REST,((.16,.20,-.12),(.24,.42,.0),(.1,.9,.05))),expr='gentle',headrot=(4,8,0),finbend=.2,spread=.62); rock((0,.02,.70),.45,3,1.0); emblem_cup((.42,-.60,1.80),.32); group(0,(0,0,-.35)); rocks([((-2.3,2.4,.0),.9,5)]); sea(); shoot(R+'9.png',(.05,0,1.62),0,4,1,*V,persp=(6.2,72))
