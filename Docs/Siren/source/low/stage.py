import sys; sys.path.insert(0,'/home/user/siren2/low')
from poses import *
import bpy_extras
# 1 unit = 1 cm. real: table, cup (line). virtual: water slab 4cm, rock, ship 26cm, siren 4.2cm
WZ=3.8; RP=22.0; ROCK=(-9.6,1.0); K=1.6
AH=((.13,.20,-.06),(-.12,.33,.24),(-.5,.2,.8)); OP=((.20,.16,.0),(.36,.36,.12),(.5,.7,.3)); REST=((.12,-.05,-.27),(.17,.05,-.52),(.2,.5,-.8))
HOLD=((.11,.16,-.18),(-.02,.36,-.02),(-.6,.5,.4)); GIVE=((.16,.20,-.12),(.24,.42,.0),(.1,.9,.05)); UP=((.24,.06,-.13),(.43,.18,.06),(.4,.2,.9))
def group(i0,loc,s=1,rz=0,pre=None):
    M=Matrix.Translation(loc)@Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Scale(s,4)
    if pre is not None: M=M@pre
    e=bpy.data.objects.new('E',None); bpy.context.collection.objects.link(e); e.matrix_world=M
    for o in OBJ[i0:]: o.parent=e
def realcup():
    COL['paper']=(253,251,245); i=len(OBJ)
    old={k:COL[k] for k in('cup','band','lid')}
    for k in old: COL[k]=(253,251,245)
    cup((0,0,0),1.0)
    n=8; v=[];uv=[]
    for a in range(n+1):
        for b in range(n+1):
            u=a/n*2-1;w=b/n*2-1;z=.60+w*.215;r=.30+.125*z/1.2+.018;t=u*.215/r; v.append((r*math.sin(t),-r*math.cos(t),z)); uv.append((a/n,b/n))
    mesh('emblem',v,[(a*(n+1)+b,(a+1)*(n+1)+b,(a+1)*(n+1)+b+1,a*(n+1)+b+1) for a in range(n) for b in range(n) if ((a+.5)/n*2-1)**2+((b+.5)/n*2-1)**2<9],mat('embl','emblem_line'),uv=uv,ol=0)
    group(i,(0,0,0),12/1.315); COL.update(old)
    for m in list(MATS):
        if m[0] in('cup','band','lid'): MATS.pop(m)
def table():
    COL['paper']=(253,251,245); n=48; R=40; v=[(R*math.cos(2*math.pi*j/n),R*math.sin(2*math.pi*j/n),0) for j in range(n)]
    mesh('table',v,[tuple(range(n))],mat('paper'),ol=0,smooth=False)
    m=outline(); tube('edge',[(R*math.cos(w),R*math.sin(w),-.1) for w in np.linspace(0,2*np.pi,121)],.16,mat('dark'),f0=(0,0,1),ol=0,n=6)
SKIP=(); CLR=1.0
def Rb(w): return np.clip(31.5+3.6*np.sin(2*w+.9)+2.6*np.sin(3*w+2.2)+1.5*np.sin(5*w+.6),29,38)
def hgt(x,y,lv=WZ):
    r=np.hypot(x,y); w=np.arctan2(y,x); t=np.clip((Rb(w)-r)/9,0,1); t=t*t*(3-2*t)
    return .10+t*(lv-.1+.38*np.sin(4*w-r*.16)+.22*np.sin(7*w+r*.30+1))
def vca():
    if 'vca' in MATS: return MATS['vca']
    m=bpy.data.materials.new('vca'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.35; b.inputs['Specular IOR Level'].default_value=.25
    t=m.node_tree.nodes.new('ShaderNodeVertexColor'); t.layer_name='Col'; m.node_tree.links.new(t.outputs[0],b.inputs['Base Color']); m.node_tree.links.new(t.outputs[1],b.inputs['Alpha']); MATS['vca']=m; return m
def vmesh(name,V,F,C,al=1.,shadow=True):
    me=bpy.data.meshes.new(name); me.from_pydata(A(V,float).tolist(),[],[tuple(map(int,q)) for q in F]); me.materials.append(vca()); C=np.broadcast_to(A(C,float)/255,(len(V),3)); lin=np.where(C<=.04045,C/12.92,((C+.055)/1.055)**2.4)
    ca=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.column_stack([lin,np.broadcast_to(al,(len(V),))]).ravel()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.visible_shadow=shadow; OBJ.append(o); return o
def blobs(name,B,col=(252,253,250)):
    """soft rounded foam, one mesh"""
    V=[];F=[];o=0; n,m=12,8
    for (x,y,z),r,sq in B:
        i,j=np.meshgrid(np.arange(m+1),np.arange(n),indexing='ij'); p=np.pi*i/m; w=2*np.pi*j/n; V.append(np.stack([x+r*np.sin(p)*np.cos(w),y+r*np.sin(p)*np.sin(w),z+r*sq*np.cos(p)],-1).reshape(-1,3))
        i,j=np.meshgrid(np.arange(m),np.arange(n),indexing='ij'); F.append(np.stack([i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n],-1).reshape(-1,4)+o); o+=(m+1)*n
    return _ico(name,B,col)
def _ico(name,B,col):
    g=(1+5**.5)/2; I=A([(-1,g,0),(1,g,0),(-1,-g,0),(1,-g,0),(0,-1,g),(0,1,g),(0,-1,-g),(0,1,-g),(g,0,-1),(g,0,1),(-g,0,-1),(-g,0,1)])/math.hypot(1,g)*1.12; Q=A([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]);
    E={}; J=[v for v in I]; QQ=[]
    def md(a,b):
        k=(min(a,b),max(a,b))
        if k not in E: p=J[a]+J[b]; J.append(p/np.linalg.norm(p)*1.12); E[k]=len(J)-1
        return E[k]
    for a,b,c in Q: x,y,z=md(a,b),md(b,c),md(c,a); QQ+=[(a,x,z),(b,y,x),(c,z,y),(x,y,z)]
    J=A(J)*.95; QQ=A(QQ); rg=np.random.RandomState(1); V=[];F=[]; o=0; big=np.quantile([b[1] for b in B],.72)
    med=np.median([b[1] for b in B]); B=[b for i,b in enumerate(B) if b[1]>=med or i%2]
    for (x,y,z),r,sq in B:
        X,Y=(J,QQ) if r>=big else (I,Q); V.append((X@rot(*rg.uniform(0,360,3)).T)*r*A([1,1,sq])+A([x,y,z])); F.append(Y+o); o+=len(X)
    if V: vmesh(name,np.concatenate(V),np.concatenate(F),col)
def stroke(P,r,c):
    P=A(P,float); K_=14 if len(P)==60 else 8; P=P[np.linspace(0,len(P)-1,K_).round().astype(int)]; k=K_; u=np.linspace(0,1,k); R=r*1.15*np.sin(np.pi*u)**.6+.004; T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; S=np.cross(T,[0,0,1.]); S/=np.linalg.norm(S,axis=1)[:,None]
    V=np.concatenate([P+R[:,None]*S,P-R[:,None]*S])+A([0,0,.05 if r==.07 else .11]); vmesh('stroke',V,[(i,i+1,k+i+1,k+i) for i in range(k-1)],c,shadow=False)
W0,W1,W2,W3=A([120,202,212.]),A([82,178,194.]),A([48,144,168.]),A([252,253,250.])
def wave(th,r0,r1,H,seed=0,lv=WZ):
    """one smooth curling wave; its crest runs outward from the cup and it travels round the cup with the ship"""
    rg=np.random.RandomState(seed); N=int((r1-r0)/.11); w0=math.radians(th); rows=[];C=[];AL=[];B=[]
    for i in range(N+1):
        u=i/N; r=r0+(r1-r0)*u; e=math.sin(math.pi*u**1.55)**1.25; h=max(.02,H*e); lag=-.62*(u-.5)-.10*(2*u-1)**2-.015*math.sin(u*9+seed)
        s=np.linspace(0,1,15); T=list(-(2.0*h+3.2*min(1,e*2))*(1-s)); Z=list(h*s**2.3*(2.1-1.1*s)); kc=[np.clip((x-.0)/.9,0,1) for x in s]; col=[W0+(W1-W0)*min(1,k*1.5) if k<.66 else W1+(W2-W1)*(k-.66)*2.2 for k in kc]; al=list(np.clip(s*1.5,0,1)**1.5*.96*min(1,e*3))
        ph=np.linspace(math.pi/2,-math.pi*.36,13)[1:]; cr=h*.27; T+=list(1.35*cr*np.cos(ph)); Z+=list(h-cr+cr*np.sin(ph)); col+=[W2*(1-f)+W3*f for f in np.clip((np.arange(12)-1.2+.25*math.sin(r*2.1+seed))/1.2,0,1)]; al+=[min(1,e*4)]*12
        s=np.linspace(0,1,14); T+=list(.10*h+1.5*h*s); Z+=list(.60*h*(1-s)**2.6); col+=[W2*(1-k)+W0*k for k in s**.8]; al+=list(np.clip((1-s)*1.8,0,1)*.95*min(1,e*3))
        rib=0*max(0,math.sin(r*4.6+.6*math.sin(r*1.3)))**6; col=[c+(W3-c)*.10*rib for c in col]
        T=A(T);Z=A(Z); w=w0+lag+T/r; x,y=r*np.cos(w),r*np.sin(w); g=hgt(x,y,lv); rows.append(np.column_stack([x,y,g+Z-.03])); C+=col; AL+=al
        if e*H>1.0 and i%3==0:
            for q in range(2): p=rows[-1][rg.randint(19,27)]; rad=h*rg.uniform(.055,.12)+.05; B.append((p+rg.uniform(-.05,.05,3)*h,rad,.85))
            if rg.rand()<.10: B.append((rows[-1][26]+A([-math.sin(w0),math.cos(w0),0])*h*rg.uniform(.15,.5)+A([0,0,h*rg.uniform(-.1,.45)]),rg.uniform(.10,.2),1))
    k=len(rows[0]); ri=np.unique(np.linspace(0,N,34).round().astype(int)); ci=A([0,4,7,9,11,13,14,16,18,20,22,24,26,27,29,32,35,40]); C=A(C,float).reshape(N+1,k,3)[ri][:,ci].reshape(-1,3); AL=A(AL,float).reshape(N+1,k)[ri][:,ci].ravel(); rows=[rows[i][ci] for i in ri]; N=len(ri)-1
    V=np.concatenate(rows); k=len(rows[0]); vmesh('wave',V,[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(N) for j in range(k-1)],C,AL); blobs('foam',B)
def water(lv=WZ,th=None,big=1.0):
    rg=np.random.RandomState(4); n=56; q=np.linspace(0,1,14); V=[];C=[];AL=[]
    for t in q:
        w=2*np.pi*np.arange(n)/n; r=t*Rb(w); x,y=r*np.cos(w),r*np.sin(w); V.append(np.column_stack([x,y,hgt(x,y,lv)])); f=np.clip((1-t)/.35,0,1); C.append(np.tile((1-f)*A([176,228,230.])+f*A([72,178,194.]),(n,1))); AL.append(np.full(n,(.20+.36*f)*CLR))
    k=len(q); vmesh('water',np.concatenate(V),[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)],np.concatenate(C),np.concatenate(AL),shadow=False)
    # thin foam where the water runs out over the table, broken in places
    for off,rad,seg,c in((0,.26,9,(255,255,255)),(-1.5,.13,7,(206,240,240)),(.12,.07,9,(98,190,200))):
        for i in range(seg):
            a0=2*np.pi*(i+rg.uniform(0,.2))/seg; g=np.linspace(a0,a0+2*np.pi/seg*rg.uniform(.75,1.05),60); r=Rb(g)+off+.25*np.sin(g*17+off); x,y=r*np.cos(g),r*np.sin(g); stroke(np.column_stack([x,y,hgt(x,y,lv)+.05]),rad,c)
    for i in range(34):                            # a few calm flow lines
        r0=rg.uniform(7,27); a0=rg.uniform(0,2*np.pi); L=rg.uniform(4,11)/r0; g=np.linspace(a0,a0+L,30); r=np.minimum(r0+.7*np.sin(3*g+i),Rb(g)-1.5); x,y=r*np.cos(g),r*np.sin(g); wd=rg.uniform(.07,.13)
        if th is not None and np.any((x<-1)&(x>-20)&(abs(y)<16)): continue
        stroke(np.column_stack([x,y,hgt(x,y,lv)+.04]),wd,[(232,250,249),(232,250,249),(110,198,208)][i%3])
    if th is not None:
        for i,(o,r0,r1,H) in enumerate(((64,12,37,6.8),(-62,13,37,6.0),(150,13,37,5.0))):
            if i in SKIP: continue
            wave(th+o,r0,min(r1,float(Rb(math.radians(th+o)-.4))+.8),H*big,i,lv)
def _dense(seed,squash):
    rnd=np.random.RandomState(seed); D=[(nrm(rnd.randn(3)),.78+.18*rnd.rand()) for _ in range(16)]; v=[]
    for i in range(21):
        for j in range(40): t_=math.pi*i/20; w=2*math.pi*j/40; d=A([math.sin(t_)*math.cos(w),math.sin(t_)*math.sin(w),math.cos(t_)]); k=min([1]+[h/max(1e-3,d@q) for q,h in D if d@q>0]); v.append(k*d*A([1,1,squash]))
    return A(v)
def drop(x,y):
    bpy.context.view_layer.update(); z=0
    for o in OBJ:
        if o.name.split('.')[0]=='rock':
            I=o.matrix_world.inverted(); p=I@Vector((x,y,60)); d=(I.to_3x3()@Vector((0,0,-1))).normalized(); h,l,_,_=o.ray_cast(p,d)
            if h: z=max(z,(o.matrix_world@l).z)
    return z
def rk(c,r,seed,sq=1.0):
    i=len(OBJ); rock((0,0,0),1.0,seed,sq); group(i,c,r); m=r*A([v.co for v in OBJ[i].data.vertices])+A(c); q=max(0,(WZ-c[2])/(r*sq)) if WZ>c[2] else 0
    m0=_dense(seed,sq)*r+A(c); rg=np.random.RandomState(seed); lo=m0[np.abs(m0[:,2]-hgt(m0[:,0],m0[:,1]))<.55]; B=[]
    for p in lo[::1]:
        if math.hypot(p[0],p[1])>4.6 and rg.rand()<.55: B.append(((p[0]+rg.uniform(-.3,.3),p[1]+rg.uniform(-.3,.3),float(hgt(p[0],p[1]))),rg.choice([.16,.25,.4,.6]),.55))
    blobs('foam',B); return m
def bigrock(cups=True):
    x,y=ROCK; M=[rk((x-.6,y,4.0),8.0,3,1.62),rk((x-4.4,y-5.6,2.6),5.6,5,1.1),rk((x-.6,y+8.6,2.4),5.6,8,1.0),rk((x+2.2,y-8.6,1.6),3.9,9,.95),rk((x-6.6,y+4.6,2.2),4.6,11,1.05)]
    M=np.concatenate(M); at=lambda cx,cy,q=.8:M[np.hypot(M[:,0]-cx,M[:,1]-cy)<q][:,2]
    if cups:
        for cx,cy in((x-5.4,y-7.2),(x+.3,y+10.2),(x+2.2,y-8.6)):
            i=len(OBJ); cup((0,0,0),1.0); group(i,(cx,cy,drop(cx,cy)-.12),1.45)
    return drop(*ROCK)
def seat(top,yaw,arms,expr,hr=(0,0,0),cupin=None):
    print('TOP',top)
    i=len(OBJ); sit(arms=arms,expr=expr,headrot=hr)
    if cupin: cup(cupin,.30 if cupin[0] else .24)
    rock((0,.02,.70),.45,3,1.0); group(i,(ROCK[0],ROCK[1],top-.42*K+.28),K,yaw)
def boat(th,wax=False,lv=WZ):
    a=math.radians(th); i=len(OBJ); ship((0,0,0),5.2,0,face=-50 if True else 0,furl=True,wax=wax); group(i,(RP*math.cos(a),RP*math.sin(a),lv-.35),16/5.2,th+90,Matrix.Rotation(math.radians(-6),4,'Y')@Matrix.Rotation(math.radians(4),4,'X'))
def toward(th):  # yaw so that siren (front -y) looks at point at angle th on the path
    a=math.radians(th); dx,dy=RP*math.cos(a)-ROCK[0],RP*math.sin(a)-ROCK[1]; return math.degrees(math.atan2(dx,-dy))
def cam(az,el,dist,tgt=(0,0,8),lens=40): return dict(az=az,el=el,dist=dist,tgt=tgt,lens=lens)
def snap(fn,c,V=(1280,720)): shoot(O+'s_'+fn+'.png',c['tgt'],c['az'],c['el'],1,*V,persp=(c['dist'],c['lens']))
P=(ROCK[0],ROCK[1],13)
def base(cups=True,th=None): reset(); table(); realcup(); water(th=th); return bigrock(cups)
def run(q):
    global SKIP,CLR
    CLR=.75 if q=='3' else 1.0
    SKIP=(1,) if q=='4' else ()
    if q=='1': reset(); table(); realcup(); snap('1',cam(0,24,66))
    if q=='2': reset(); table(); realcup(); water(1.6,th=150,big=.45); boat(150,lv=1.6); snap('2',cam(0,30,90,(0,0,5)))
    if q=='3':
        base(False,-112); boat(-112); i=len(OBJ); th=math.radians(-112)
        siren([(1.0,0,.10),(.75,0,.04),(.5,0,0),(.25,0,0),(-.1,0,.05),(-.45,0,0),(-.80,0,.08)],arms={-1:((.10,.05,.27),(.02,.1,.52),(-.1,0,1)),1:((.22,.0,.10),(.42,.0,-.05),(.8,0,-.4))},expr='excited',headrot=(-25,0,0),front=(0,0,-1),spread=.55)
        group(i,(-10.4,-23.6,2.2),K,-112,Matrix.Rotation(math.radians(75),4,'X')); snap('3',cam(-12,50,27,(-8.6,-22.3,3)))
    if q=='4':
        base(False,-62); boat(-62); i=len(OBJ); siren(RISE,arms={-1:UP,1:UP},expr='excited',headrot=(-10,0,0)); clip(1.45,i); swirl((0,.02,1.45),.6); group(i,(-9.5,-20.5,WZ-1.30*K),K,28); snap('4',cam(-12,24,34,(-3.5,-15,5)))
    if q=='5': t=base(True,-70); boat(-70); seat(t,8,{-1:REST,1:AH},'closed',(2,-3,0)); snap('5',cam(-4,12,18,(ROCK[0]+1.2,1,18.6)))
    if q in('6','6M','6L','6B','6R','6T'):
        t=base(True,-48); boat(-48); seat(t,toward(-48),{-1:OP,1:OP},'sing',(-8,0,0))
        c={'6':cam(0,28,92),'6L':cam(-90,28,92),'6B':cam(180,28,92),'6R':cam(90,28,92),'6T':cam(0,68,92)}
        if q=='6':
            for k in ('6R','6B','6L','6'): snap(k,c[k],(960,600))
            pass
        if q in('6','6M'): snap('6m',cam(0,27,88,(0,0,8)))
    if q=='7': t=base(True,-25); boat(-25,True); seat(t,toward(-25),{-1:OP,1:OP},'sing',(-8,0,0)); snap('7',cam(54,21,64,(6.5,-4.5,9.5)))
    if q=='8': t=base(True,68); boat(68,True); seat(t,62,{-1:HOLD,1:HOLD},'sad',(12,0,0),(0,-.42,1.60)); snap('8',cam(8,19,42,(-2.5,2,15)))
    if q=='9': t=base(True,80); boat(80,True); seat(t,0,{-1:REST,1:GIVE},'gentle',(-6,6,0),(.42,-.60,1.80)); snap('9',cam(0,12,15.5,(ROCK[0]+.9,1,18.7)))
def vis(ths):
    res={}
    for th in ths:
        t=base(True,th); n0=len(OBJ); seat(t,0,{-1:OP,1:OP},'sing'); n1=len(OBJ); boat(th)
        for o in OBJ: o.modifiers.clear()
        for o in OBJ:
            if o.name.split('.')[0] in('zz',): o.hide_viewport=True
        dg=bpy.context.evaluated_depsgraph_get(); sir={o.name for o in OBJ[n0:n1]}
        M=OBJ[n0].matrix_world; pts=[M@Vector(p) for p in((0,-.0,2.35),(.0,0,2.6),(0,.0,1.75),(.2,0,2.3),(-.2,0,2.3))]
        for el in(10,20,35,55):
            for az in range(0,360,15):
                a,e=math.radians(az),math.radians(el); c=Vector((0,0,9))+62*Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))
                k=0
                for p in pts:
                    d=(p-c); h,loc,_,_,ob,_=bpy.context.scene.ray_cast(dg,c,d.normalized(),distance=d.length+3)
                    k+=bool(h and ob.name in sir)
                res[(th,el,az)]=k
    N=len(res); print('VIS all',N,'full>=3/5:',sum(v>=3 for v in res.values()),'hidden:',[k for k,v in res.items() if v==0])
for q in sys.argv[1:]: vis([int(k) for k in q[3:].split(',')]) if q[:3]=='vis' else run(q)
