import bpy, math, random
import numpy as np
from scipy.interpolate import CubicSpline
from mathutils import Vector, Matrix
A=np.array
def srgb(c): 
    c=A(c,float)/255; return tuple(np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4))+(1,)
COL=dict(skin=(240,205,180),hair1=(176,74,38),hair2=(150,58,32),gold=(222,170,66),fin=(38,146,138),wax=(246,206,96),table=(196,150,104),beard=(92,62,44),cream=(244,232,204),base=(150,172,162),cup=(247,241,228),band=(24,96,70),lid=(252,250,245),wood=(142,84,48),sail=(246,234,208),stripe=(178,66,44),rock=(134,126,122),water=(120,200,206),foam=(236,248,248),dark=(52,30,28),man=(60,50,52))
MATS={}
def mat(name,tex=None,rough=.6,metal=0,alpha=1):
    k=(name,tex)
    if k in MATS: return MATS[k]
    m=bpy.data.materials.new(name if not tex else 'tex_'+name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    b.inputs['Metallic'].default_value=metal; b.inputs['Specular IOR Level'].default_value=.25
    if tex:
        t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'/home/user/siren2/tex/{tex}.png',check_existing=True)
        m.node_tree.links.new(t.outputs[0],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=srgb(COL[name])
    if alpha<1: b.inputs['Alpha'].default_value=alpha
    MATS[k]=m; return m
def outline():
    if 'ol' in MATS: return MATS['ol']
    m=bpy.data.materials.new('outline'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear()
    o=n.new('ShaderNodeOutputMaterial'); mx=n.new('ShaderNodeMixShader'); tr=n.new('ShaderNodeBsdfTransparent'); e=n.new('ShaderNodeEmission')
    e.inputs[0].default_value=srgb((62,34,30)); g=n.new('ShaderNodeNewGeometry'); lp=n.new('ShaderNodeLightPath'); mt=n.new('ShaderNodeMath'); mt.operation='MULTIPLY'
    inv=n.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1
    l.new(g.outputs['Backfacing'],inv.inputs[1]); l.new(inv.outputs[0],mt.inputs[0]); l.new(lp.outputs['Is Camera Ray'],mt.inputs[1])
    l.new(mt.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(e.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0])
    MATS['ol']=m; return m
OBJ=[]
def mesh(name,v,f,mats,mi=None,uv=None,ol=.0065,vc=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,p)) for p in v],[],[tuple(map(int,q)) for q in f])
    for m in (mats if isinstance(mats,list) else [mats]): me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index',mi)
    if uv is not None:
        u=me.uv_layers.new(); idx=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',idx)
        if callable(uv): d=uv(me,idx)
        else: d=A(uv)[idx]
        u.data.foreach_set('uv',d.ravel())
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    import bmesh
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    if ol:
        me.materials.append(outline()); s=o.modifiers.new('ol','SOLIDIFY'); s.thickness=ol; s.offset=1; s.use_flip_normals=True; s.use_rim=False; s.material_offset=len(me.materials)-1
    OBJ.append(o); return o
def nrm(v): return v/(np.linalg.norm(v)+1e-12)
def frames(P,f0):
    T=np.gradient(P,axis=0); T=A([nrm(t) for t in T]); F=[]; f=A(f0,float)
    for t in T: f=nrm(f-t*np.dot(f,t)); F.append(f)
    F=A(F); return T,F,np.cross(F,T)      # side = front x tangent
def spl(pts,n,k=None):
    pts=A(pts,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
    s=CubicSpline(d,pts); return s(np.linspace(0,d[-1],n)),d
TK=dict(lock=(18,6),arm=(12,8),rail=(15,5),stem=(9,6),stern=(9,6),edge=(49,3),neck=(3,8),mast=(2,6),yard=(3,5),furl=(3,6),oar=(3,4),finger=(3,5),thumb=(3,5),coral=(2,5),twig=(3,3),spoke=(2,4),mn=(2,6),mbrow=(2,3),mmouth=(2,3),marm=(3,5))
def tube(name,P,R,m,f0=(0,-1,.01),n=12,flat=1,ol=.0065,caps=True):
    P=A(P,float); R=np.array(np.broadcast_to(R,(len(P),)),float); K_,n=TK[name]; ii=np.unique(np.linspace(0,len(P)-1,min(K_,len(P))).round().astype(int)); P=P[ii];R=R[ii]
    if n<=8: R=R*(1/math.cos(math.pi/n))**.5
    T,F,S=frames(P,f0); k=len(P); a=np.linspace(0,2*np.pi,n,endpoint=False)
    v=[P[i]+R[i]*(np.cos(q)*S[i]+flat*np.sin(q)*F[i]) for i in range(k) for q in a]
    f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]
    if caps:
        v+= [P[0]-T[0]*R[0]*.6,P[-1]+T[-1]*R[-1]*.6]; c=k*n
        f+=[(c,(j+1)%n,j) for j in range(n)]+[(c+1,(k-1)*n+j,(k-1)*n+(j+1)%n) for j in range(n)]
    return mesh(name,v,f,m,ol=ol)
EN=dict(mb=10,mh=12,mhair=12,mbeard=10,mnose=6,mear=6,wax=6,meye=6,mmouth=6,shoulder=10,palm=8,ear=6,bead=6,hub=6)
def ellip(name,c,r,m,M=np.eye(3),ol=.0065,n=24):
    n=EN[name]; r=A(r,float)*(1/math.cos(math.pi/n))**.5
    v=[];f=[]
    for i in range(n//2+1):
        t=math.pi*i/(n//2)
        for j in range(n):
            q=2*math.pi*j/n; v.append(A(c)+M@(A(r)*A([math.sin(t)*math.cos(q),math.sin(t)*math.sin(q),math.cos(t)])))
    for i in range(n//2):
        for j in range(n): f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    o=mesh(name,v,f,m,ol=0)
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.to_mesh(o.data); bm.free()
    if ol:
        o.data.materials.append(outline()); s=o.modifiers.new('ol','SOLIDIFY'); s.thickness=ol; s.offset=1; s.use_flip_normals=True; s.use_rim=False; s.material_offset=1
    return o
def torus(name,c,ax,R,r,m,ry=None,n=48,ol=.004,sx=None):
    ax=nrm(A(ax,float)); s=nrm(sx if sx is not None else np.cross(ax,A([.0123,.99,.1]))); s=nrm(s-ax*np.dot(s,ax)); t=np.cross(ax,s); ry=ry or R
    n=dict(collar=14,armhole=12,cuff=12,belt=18,crown=22,crown2=22,wheel=12,rope=10)[name]; k=4; r=r*1.12; q_=1/math.cos(math.pi/n); R=R*q_; ry=ry*q_
    a=np.linspace(0,2*np.pi,n,endpoint=False); v=[];f=[]
    for q in a:
        d=nrm(math.cos(q)*s*ry+math.sin(q)*t*R) ; p=A(c)+R*math.cos(q)*s+ry*math.sin(q)*t
        for b in range(k):
            w=2*math.pi*b/k; v.append(p+r*(math.cos(w)*d+math.sin(w)*ax))
    for i in range(n):
        for b in range(k): f.append((i*k+b,i*k+(b+1)%k,((i+1)%n)*k+(b+1)%k,((i+1)%n)*k+b))
    return mesh(name,v,f,m,ol=ol)
def rot(rx=0,ry=0,rz=0): return A(Matrix.Rotation(math.radians(rz),3,'Z')@Matrix.Rotation(math.radians(ry),3,'Y')@Matrix.Rotation(math.radians(rx),3,'X'))

PROF=A([[0,.068,.068],[.05,.074,.072],[.09,.10,.085],[.125,.17,.10],[.17,.205,.112],[.24,.198,.128],[.32,.182,.135],[.42,.158,.12],[.52,.146,.110],[.64,.172,.13],[.78,.196,.15],[.95,.186,.146],[1.15,.15,.122],[1.4,.098,.084],[1.6,.058,.052],[1.76,.036,.034]])
STR=[(0,0,2.0),(0,.0,1.75),(0,.0,1.5),(0,0,1.25),(0,0,.8),(0,0,.24)]
def siren(spine=STR,arms=None,expr='neutral',headrot=(0,0,0),dressed=True,front=(0,-1,0),finspread=1,finbend=0.0,tail=None,spread=.40,hairlift=0,root=np.eye(3),off=(0,0,0)):
    """arms: per side(-1,+1) (elbow,wrist,handdir) in chest coords: x lateral outwards, y front, z up"""
    P,_=spl(spine,111); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    P=(P*1.0); P=(root@P.T).T+A(off); fr=root@A(front,float)
    T,F,S=frames(P,fr)             # S points to character's left? sign fixed below
    sg=1
    def at(s):
        s=np.clip(s,0,L[-1]); g=lambda Q:A([np.interp(s,L,Q[:,i]) for i in range(3)]); return g(P),nrm(g(T)),nrm(g(F)),nrm(g(S))
    rx=CubicSpline(PROF[:,0],PROF[:,1]); ry=CubicSpline(PROF[:,0],PROF[:,2]); LL=PROF[-1,0]; q=L/L[-1]*LL
    # trunk tube, closes at the crotch; two tails take over
    n=16; a=np.linspace(0,2*np.pi,n+1); v=[];uv=[]; QE=.88
    qs=np.r_[[0,.05,.09,.125,.17,.24,.32,.42,.52,.61,.70],.70+(QE-.70)*np.sin(np.linspace(0,np.pi/2,5))[1:]]
    N=n+1
    for qq in qs:
        p_,t_,f_,s_=at(qq/LL*L[-1]); kk=math.sqrt(max(1e-6,1-((qq-.70)/(QE-.70))**2)) if qq>.70 else 1
        for j,w in enumerate(a):
            v.append(p_+rx(min(qq,.78))*kk*math.sin(w)*s_-ry(min(qq,.78))*kk*math.cos(w)*f_); uv.append((j/n,1-qq/LL))
    f=[(i*N+j,i*N+j+1,(i+1)*N+j+1,(i+1)*N+j) for i in range(len(qs)-1) for j in range(n)]
    mesh('body',v,f,mat('scale','scale',.42) if dressed else mat('base'),uv=uv)
    ENDS=[]
    for sd in(-1,1):
        qt=np.linspace(.60,LL,15); pts=[]
        for qq in qt:
            p_,t_,f_,s_=at(qq/LL*L[-1]); u=max(0,(qq-.70)/(LL-.70))
            o=A(tail(sd,u) if tail else (0,0,0),float)
            pts.append(p_+s_*sd*(.090+.06*u+spread*u**3.2+o[0])+f_*o[1]-t_*(.20*u**5+o[2]))
        pts=A(pts); Tt,Ft,St=frames(pts,at(.6/LL*L[-1])[2]); rr=np.interp(qt,[.60,.70,.85,1.1,1.4,1.62,LL],[.085,.114,.116,.094,.062,.042,.030]); v=[];uv=[]
        for i in range(15):
            for j,w in enumerate(a):
                v.append(pts[i]+rr[i]*(math.sin(w)*St[i]-math.cos(w)*Ft[i])); uv.append((j/n*14/22,1-qt[i]/LL))
        mesh('tail',v,[(i*N+j,i*N+j+1,(i+1)*N+j+1,(i+1)*N+j) for i in range(14) for j in range(n)],mat('scale','scale',.42) if dressed else mat('base'),uv=uv)
        ENDS.append((pts[-1],Tt[-1],Ft[-1],St[-1]))
    gold=mat('gold',rough=.3,metal=.35); skin=mat('skin')
    # neck + head frame
    p0,t0,f0,s0=at(0); up=-t0; B=np.column_stack([s0,-f0,up])   # local x=side, y=back, z=up
    H=B@rot(*headrot); hc=p0+up*.05+H@A([0,-.02,.30])
    tube('neck',[p0-up*.06,p0+up*.05,p0+up*.05+H@A([0,.0,.12])],[.062,.056,.06],skin,f0=f0)
    if dressed: torus('collar',p0+up*.0,up,.07,.012,gold)
    # head
    hv=[];hf=[];mi=[];n=28;m_=22
    def hp(t,w,k=1.):
        x,y,z=math.sin(t)*math.sin(w),-math.sin(t)*math.cos(w),math.cos(t)
        dn=max(0,-z); sc=1-.40*dn**1.7
        X=x*.262*sc; Y=y*(.262 if y>0 else .25)*(1-.26*dn**1.8); Z=z*(.30 if z>0 else .315)
        if y>0: Y*=1.08-.25*dn
        X*=k;Y*=k;Z*=k
        if k==1:
            Y-=.034*math.exp(-((X/.024)**2+((Z+.092)/.028)**2))*(y<0)+.012*math.exp(-((X/.02)**2+((Z+.03)/.05)**2))*(y<0)
            Y-=.012*math.exp(-((X/.05)**2+((Z+.18)/.03)**2))*(y<0)+.012*math.exp(-((X/.05)**2+((Z+.27)/.04)**2))*(y<0)
        return A([X,Y,Z])
    loc=[]
    for i in range(m_+1):
        for j in range(n): loc.append(hp(math.pi*i/m_,2*math.pi*j/n-.45*math.sin(2*math.pi*j/n)))
    loc=A(loc); hv=(H@loc.T).T+hc
    for i in range(m_):
        for j in range(n):
            q4=(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j); hf.append(q4); mi.append(0 if loc[list(q4)][:,1].mean()<-.03 else 1)
    huv=np.column_stack([loc[:,0]/.6+.5,loc[:,2]/.7+.5])
    mesh('head',hv,hf,[mat('face_'+expr,'face_'+expr),skin],mi=mi,uv=huv)
    for s in(-1,1): ellip('ear',hc+H@A([s*.258,.02,-.03]),(.02,.04,.06),skin,H)
    # arms
    if arms is None: arms={-1:((.30,.0,.0),(.56,.0,.0),(1,0,0)),1:((.30,.0,.0),(.56,0,0),(1,0,0))}
    pc,tc,fc,sc_=at(.165/LL*L[-1])
    for s,(el,wr,hd) in arms.items():
        C=lambda p:(p[0]*s*sc_+p[1]*fc-p[2]*tc)
        sh=pc+C((.165,0,.0)); e=sh+C(el); w=sh+C(wr); h=nrm(C(hd))
        Q,_=spl([sh,(sh+e)/2,e,(e+w)/2,w],24)
        r=np.interp(np.linspace(0,1,24),[0,.15,.48,.6,1],[.062,.058,.044,.046,.030])
        tube('arm',Q,r,skin,f0=fc+.01*tc,n=20)
        if dressed:
            d=nrm(Q[3]-Q[0]); ellip('shoulder',sh+d*.0,(.073,.073,.073),mat('scale','scale',.42) if 0 else mat('band'),ol=.0065); torus('armhole',sh+d*.045,d,.062,.011,gold)
            for i_,rr in((8,.053),(20,.040)): 
                dd=nrm(Q[i_+1]-Q[i_-1]); torus('cuff',Q[i_],dd,rr,.012,gold); 
            dd=nrm(Q[21]-Q[19]); torus('cuff',Q[18],dd,.041,.008,gold)
        else: ellip('shoulder',sh,(.071,.071,.071),mat('base'))
        # hand: palm + fingers
        side=fc-h*np.dot(fc,h)
        if np.linalg.norm(side)<.3: side=-tc-h*np.dot(-tc,h)
        side=nrm(side); nn=np.cross(h,side); M=np.column_stack([h,side,nn])
        ellip('palm',w+h*.045,(.052,.036,.020),skin,M,ol=.0055)
        for k_,(o_,l_) in enumerate(((.026,.062),(.009,.074),(-.009,.070),(-.026,.054))):
            b=w+h*.078+side*o_; tube('finger',[b-h*.02,b+h*l_*.5+side*o_*.12+nn*.0,b+h*l_+side*o_*.25],[.0115,.0108,.008],skin,f0=nn,n=8,ol=.0045)
        b=w+h*.025+side*.028; tube('thumb',[b,b+h*.028+side*.026,b+h*.058+side*.034],[.013,.012,.009],skin,f0=nn,n=8,ol=.0045)
    # fin : two lobes
    for pe,te,fe,se in ENDS:
        for s in(-1,1):
            v=[];f=[];c=[];nu,nv=8,6
            for th in(-1,1):
              for i in range(nu+1):
                u=i/nu
                ang=math.radians(18+34*finspread*u**.8); 
                cen=A([math.sin(ang)*u*.50*1.0,-math.cos(ang)*u*.50+.05*u*u])   # lateral, down
                wd=.165*math.sin(math.pi*min(1,u*.93+.07))**.75*(1-.15*u)
                dv=A([math.cos(ang),math.sin(ang)])
                for j in range(nv+1):
                    w=j/nv*2-1; p=cen+dv*w*wd
                    p[0]=max(p[0],.004+0*u)
                    thick=(.022*(1-u)+.004)*math.sqrt(max(0,1-w*w))+.0025
                    rib=0*math.cos(w*math.pi*5)*u*(1-u)*2
                    bend=finbend*u*u*.35+.05*math.sin(u*3)*0
                    v.append(pe+.66*(se*s*p[0]-te*p[1]+fe*(th*thick+rib+bend))); c.append((u,w))
            N=nv+1; K=(nu+1)*N
            for i in range(nu):
                for j in range(nv):
                    f+=[(i*N+j,i*N+j+1,(i+1)*N+j+1,(i+1)*N+j),(K+i*N+j,K+(i+1)*N+j,K+(i+1)*N+j+1,K+i*N+j+1)]
            for i in range(nu): 
                for j in(0,nv): f.append((i*N+j,(i+1)*N+j,K+(i+1)*N+j,K+i*N+j))
            for j in range(nv): f.append((nu*N+j,nu*N+j+1,K+nu*N+j+1,K+nu*N+j))
            c=A(c); uvf=np.column_stack([(c[:,1]+1)/2,c[:,0]])
            mesh('fin',v,f,mat('finT','fin',.5) if dressed else mat('base'),uv=uvf)
    if dressed:
        # hip fins + belt
        i=int(np.argmin(abs(q-.60))); torus('belt',P[i],T[i],rx(.60)+.004,.011,gold,ry=ry(.60)+.004,sx=S[i])
        # crown
        cz=H@A([0,.02,.245]); C0=hc+cz; ax=H[:,2]
        coral=gold
        torus('crown',C0,ax,.185,.016,coral,sx=H[:,0]); torus('crown2',C0+ax*.035,ax,.183,.009,coral,sx=H[:,0])
        for k_ in range(11):
            w=2*math.pi*k_/11; d=H@A([math.sin(w),-math.cos(w),0]); fz=(1+math.cos(w))/2; h=.085+.075*fz
            if k_==0: continue
            b=C0+d*.184; tp=b+ax*h+d*.022
            tube('coral',[b,b+ax*h*.5+d*.002,tp],[.013,.011,.008],coral,f0=d,n=8,ol=.004); ellip('bead',tp,(.013,)*3,coral,ol=.004,n=12)
            sd=np.cross(ax,d)
            for z_ in(-1,1): 
                bb=b+ax*h*.45; tube('twig',[bb,bb+ax*.022+sd*z_*.022,bb+ax*.05+sd*z_*.028],[.009,.008,.006],coral,f0=d,n=6,ol=.0035)
        d=H@A([0,-1,0]); wc=C0+d*.198+ax*.085; torus('wheel',wc,d,.05,.009,coral); 
        for k_ in range(4):
            g=math.pi*k_/4; dd=(H[:,0]*math.cos(g)+ax*math.sin(g))*.073; tube('spoke',[wc-dd,wc,wc+dd],[.0055]*3,coral,f0=d,n=6,ol=.0035)
        ellip('hub',wc,(.017,)*3,mat('fin'),ol=.0035,n=12)
        # hair cap
        k=1.13; n=28; m_=9; v=[];f=[]
        for j in range(n):
            wd=2*math.pi*j/n; dg=math.degrees(min(wd,2*math.pi-wd))
            zb=float(np.interp(dg,[0,15,30,45,60,75,90,110,180],[.215,.205,.175,.115,.03,-.06,-.15,-.25,-.27]))
            te=math.acos(max(-1,min(1,zb/((.30 if zb>0 else .315)*k))))
            for i in range(m_+1): v.append(hc+H@(hp(te*i/m_,wd,k)+A([0,.008,0])))
        for j in range(n):
            for i in range(m_): f.append((j*(m_+1)+i,((j+1)%n)*(m_+1)+i,((j+1)%n)*(m_+1)+i+1,j*(m_+1)+i+1))
        mesh('haircap',v,f,mat('hair1',rough=.5))
        # locks
        rnd=random.Random(4)
        ph=[(-1)**k_*x for x in(38,50,62,74,88,102,116,130,144,158,172) for k_ in(0,1)]+[180,150,-150,125,-125]
        for ii,phd in enumerate(ph):
            s=1 if phd>0 else -1; w=math.radians(abs(phd)); inner=ii>=22
            K=lambda z,rr:hc+H@A([s*math.sin(w)*.262*rr,-math.cos(w)*.27*rr+.01,z])
            frontl=abs(phd)<76
            pts=[hc+H@A([s*.02+s*math.sin(w)*.03,-math.cos(w)*.08+.02,.335]),K(.24,.74),K(.08,1.13),K(-.12,1.2)]
            if frontl:
                i_={38:0,50:0,62:1,74:2}[abs(phd)]
                lat=[.10,.0,.175,.235][[38,50,62,74].index(abs(phd))]; lat=[.075,.125,.175,.225][[38,50,62,74].index(abs(phd))]
                wp=[(.06,lat+.045,.195),(.24,lat+.01,.185),(.42,lat*.95+.02,.165),(.56+.03*rnd.random()-.05*i_,lat*.8,.165)]
                if abs(phd)==38: pts=[pts[0],K(.24,.78),K(.1,1.14),hc+H@A([s*.245,-.14,-.10])]
            else:
                e=(abs(phd)-82)/98; lat=.33*math.cos(e*1.45); fw=-(.17+.07*math.sin(e*1.5))
                ln=.80+.10*rnd.random()+.1*e
                wp=[(.06,lat*.95,fw*.95),(.28,lat*1.05,fw*1.08),(.52,lat*.95,fw*1.12),(ln,lat*.75+.03,fw*1.1)]
                if inner: wp=[(a_,b_*.8,c_*.86) for a_,b_,c_ in wp]
            for a_,lt,fw in wp:
                p,t,f_,s_=at(a_/LL*L[-1]); 
                wv=.018*math.sin(a_*9+ii*1.7)
                pts.append(p+s_*s*(lt+wv)+f_*(fw*1.0)+ (A([0,0,1])*hairlift*a_ if hairlift else 0) - (f_*hairlift*a_*0))
            Q,_=spl(pts,54); u=np.linspace(0,1,54)
            # waves
            _,Fq,Sq=frames(Q,fc); amp=.020*np.clip((u-.4)*3,0,1)
            Q=Q+Sq*(amp*np.sin(u*19+ii*2.1))[:,None]+Fq*(.5*amp*np.cos(u*17+ii))[:,None]
            r0=.050 if frontl else .066
            R=np.interp(u,[0,.12,.35,.7,.9,1],[.03,r0*.9,r0,r0*.92,r0*.55,.008])
            tube('lock',Q,R,mat('hair1' if ii%3 else 'hair2',rough=.5),f0=fc,n=14,flat=.72)
def ship(o,s,yaw=0,face=-50,furl=False,wax=True):
    big=s>2
    M=rot(0,0,yaw); W=lambda p:A(o)+s*(M@A(p,float)); wood=mat('wood')
    v=[];f=[];n=16;k=8
    for i in range(n+1):
        u=i/n*2-1; w=.17*(1-abs(u)**2.6)**.7+.004; z0=.02+.16*abs(u)**3; zt=.17+.20*abs(u)**4
        for j in range(k+1):
            g=math.pi*j/k; v.append(W((u*.72,-math.cos(g)*w*(1),zt-(zt-z0)*math.sin(g)**.8)))
    N=k+1; f=[(i*N+j,i*N+j+1,(i+1)*N+j+1,(i+1)*N+j) for i in range(n) for j in range(k)]
    f+=[(i*N,(i+1)*N,(i+1)*N+k,i*N+k) for i in range(n)]
    ol=.0065*min(2.2,max(.35,s))
    mesh('hull',v,f,wood,ol=ol)
    for sd in(-1,1):
        tube('rail',[W((u*.72,sd*(.17*(1-abs(u)**2.6)**.7+.006),.17+.20*abs(u)**4)) for u in np.linspace(-1,1,31)],s*.013,mat('gold',rough=.3,metal=.35),ol=ol*.6)
        for k_ in range(6):
            x=-.36+k_*.14; tube('oar',[W((x,sd*.13,.19)),W((x-.03,sd*.24,.09)),W((x-.06,sd*.36,-.02))],[s*.008,s*.008,s*.016],wood,ol=ol*.5,n=6)
            if big:
                man(W((x+.04,sd*.075,.085)),s*.185,yaw+face,wax,False,k_+(sd>0)); continue
            ellip('man',W((x+.04,sd*.07,.235)),(s*.03,)*3,mat('skin'),ol=ol*.5,n=12); ellip('manb',W((x+.04,sd*.07,.18)),(s*.035,s*.035,s*.05),mat('stripe'),ol=ol*.5,n=12)
    tube('stem',spl([W((.70,0,.34)),W((.80,0,.46)),W((.78,0,.58)),W((.70,0,.60))],20)[0],np.linspace(s*.03,s*.012,20),wood,f0=(0,1,0),ol=ol)
    tube('stern',spl([W((-.70,0,.34)),W((-.80,0,.5)),W((-.74,0,.66)),W((-.62,0,.66))],20)[0],np.linspace(s*.03,s*.016,20),wood,f0=(0,1,0),ol=ol)
    tube('mast',[W((0,0,.1)),W((0,0,.55)),W((0,0,1.05))],s*.018,wood,ol=ol,f0=(0,1,.0)); tube('yard',[W((0,-.42,.98)),W((0,0,1.0)),W((0,.42,.98))],s*.014,wood,ol=ol,f0=(0,0,1))
    if big: man(W((0,-.04,.27)),s*.185,yaw+(face if abs(face)<60 else 0)*.3,False,True)
    if not big: ellip('odysseus',W((.0,-.035,.42)),(s*.03,s*.03,s*.035),mat('skin'),ol=ol*.5,n=12)
    if not big: ellip('odb',W((.0,-.035,.32)),(s*.036,s*.036,s*.08),mat('cream'),ol=ol*.5,n=12)
    if furl:
        for k_ in range(14):
            y0=-.38+k_*.76/14; tube('furl',[W((.02,y0,.955)),W((.02,y0+.027,.95)),W((.02,y0+.0545,.955))],s*(.036+.008*math.sin(k_*1.9)),mat('stripe' if k_%3==1 else 'sail'),f0=(0,0,1),ol=ol*.7)
        return
    v=[];f=[];mi=[];a=20;b=14
    for i in range(b+1):
        for j in range(a+1):
            y=(j/a*2-1)*(.40-.03*i/b); z=.97-.50*i/b+.05*(j/a*2-1)**2*(i/b); v.append(W((.03+.17*math.sin(math.pi*i/b*.85)*(1-.5*(j/a*2-1)**2),y,z)))
    for i in range(b):
        for j in range(a): f.append((i*(a+1)+j,i*(a+1)+j+1,(i+1)*(a+1)+j+1,(i+1)*(a+1)+j)); mi.append(1 if (j//2)%5 in(1,3) else 0)
    o_=mesh('sail',v,f,[mat('sail'),mat('stripe')],mi=mi,ol=0); m=o_.modifiers.new('s','SOLIDIFY'); m.thickness=.012*s
def man(o,s=1,yaw=0,wax=True,tied=False,seed=0):
    M=rot(0,0,yaw); W=lambda p:A(o)+s*(M@A(p,float)); sk=mat('skin'); ink=mat('dark'); tun=mat('cream' if tied else ('stripe' if seed%2 else 'band'))
    ellip('mb',W((0,0,.34)),(s*.17,s*.13,s*.28),tun,M); tube('mn',[W((0,0,.55)),W((0,0,.62)),W((0,0,.70))],s*.06,sk); ellip('mh',W((0,0,.84)),(s*.165,s*.165,s*.185),sk,M)
    ellip('mbeard',W((0,-.035,.745)),(s*.135,s*.14,s*.10),mat('beard'),M); ellip('mhair',W((0,.035,.90)),(s*.172,s*.165,s*.145),mat('beard'),M); ellip('mnose',W((0,-.175,.83)),(s*.024,s*.03,s*.032),sk,M,ol=.004)
    for d in(-1,1):
        ellip('meye',W((d*.06,-.155,.865)),(s*.017,s*.012,s*(.026 if tied else .018)),ink,M,ol=0,n=12)
        tube('mbrow',[W((d*.03,-.165,(.925 if tied else .895))),W((d*.06,-.163,.915)),W((d*.095,-.145,(.895 if tied else .915)))],s*.009,ink,ol=0,n=6)
        ellip('mear',W((d*.165,0,.83)),(s*.025,s*.04,s*.05),sk,M,ol=.004)
        if wax: ellip('wax',W((d*.198,-.012,.83)),(s*.052,s*.052,s*.056),mat('wax'),M)
        if tied: tube('marm',[W((d*.15,0,.5)),W((d*.23,.05,.36)),W((d*.12,.16,.24))],[s*.05,s*.045,s*.04],sk)
        else: tube('marm',[W((d*.15,0,.5)),W((d*.24,-.12,.38)),W((d*.13,-.30,.40))],[s*.05,s*.045,s*.04],sk); 
    if tied: ellip('mmouth',W((0,-.172,.755)),(s*.035,s*.02,s*.04),ink,M,ol=0,n=16)
    else: tube('mmouth',[W((-.035,-.178,.765)),W((0,-.186,.765)),W((.035,-.178,.765))],s*.008,ink,ol=0,n=6)
    if tied:
        for z in(.22,.32,.42): torus('rope',W((0,.03,z)),(0,0,1),s*.20,s*.02,mat('wax'),ry=s*.19,ol=.004)
def cup(o,s):
    o=A(o,float); n=18
    def rev(name,pr,m,ol=.0065):
        v=[];f=[]
        for r,z in pr:
            for j in range(n): w=2*math.pi*j/n; v.append(o+s*A([r*math.cos(w),r*math.sin(w),z]))
        for i in range(len(pr)-1):
            for j in range(n): f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
        mesh(name,v,f,m,ol=ol)
    R=lambda z:.30+.125*z/1.2
    rev('cup',[(0,0),(.30,0),(R(.4),.4),(R(.8),.8),(R(1.2),1.2)],mat('cup'))
    rev('sleeve',[(R(.33)+.001,.33),(R(.33)+.014,.335),(R(.85)+.014,.85),(R(.85)+.001,.855)],mat('band'))
    rev('lid',[(.43,1.17),(.452,1.18),(.452,1.215),(.41,1.305),(.372,1.305),(.37,1.275),(0,1.275)],mat('lid'))
def rock(c,r,seed=0,squash=.7):
    rnd=np.random.RandomState(seed); D=[(nrm(rnd.randn(3)),.78+.18*rnd.rand()) for _ in range(16)]; v=[];f=[];n=18
    for i in range(11):
        t=math.pi*i/10
        for j in range(n):
            w=2*math.pi*j/n; d=A([math.sin(t)*math.cos(w),math.sin(t)*math.sin(w),math.cos(t)]); k=min([1]+[h/max(1e-3,d@q) for q,h in D if d@q>0]); v.append(A(c)+r*k*d*A([1,1,squash]))
    for i in range(10):
        for j in range(n): f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    mesh('rock',v,f,mat('rock',rough=.9))
def swirl(c,R,m1=True):
    c=A(c,float)
    for k_,(rr,z) in enumerate(((1,0),(.78,.05),(.56,.11))):
        n=60; pts=[c+A([math.cos(w)*R*rr*(1+.03*math.sin(5*w)),math.sin(w)*R*rr*(1+.03*math.sin(5*w)),z+.025*math.sin(4*w+k_)]) for w in np.linspace(k_*2,k_*2+5.4,n)]
        u=np.linspace(0,1,n); tube('wave',pts,.045*np.sin(np.pi*u)**.6+.004,mat('foam' if k_==1 else 'water',rough=.25),f0=(0,0,1),n=12)
    for k_ in range(9):
        w=k_*2.4; ellip('drop',c+A([math.cos(w)*R*(.8+.3*(k_%3)/3),math.sin(w)*R*(.8+.3*(k_%3)/3),.16+.09*(k_%4)]),(.022+.008*(k_%3),)*3,mat('water',rough=.25),ol=.005,n=12)
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear(); OBJ.clear()
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.use_denoising=True; sc.cycles.transparent_max_bounces=48; sc.cycles.max_bounces=4
    sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.compression=15
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,.98,.95,1); w.node_tree.nodes['Background'].inputs[1].default_value=.78
def shoot(fn,center,az,el,h,W,H,persp=None,sun=1.9):
    for o in OBJ:
        if o.name.split('.')[0] in('sea','table'): o.visible_diffuse=False; o.visible_shadow=False
    sc=bpy.context.scene; c=A(center,float); a,e=math.radians(az),math.radians(el)
    d=A([math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)])
    cam=bpy.data.cameras.new('c'); cam.clip_end=2000; co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); co.location=c+d*(12 if h<20 else 300)
    co.rotation_euler=Vector(-d).to_track_quat('-Z','Y').to_euler(); cam.type='ORTHO'; cam.ortho_scale=h*max(1,W/H)
    if persp: cam.type='PERSP'; cam.lens=persp[1]; co.location=c+d*persp[0]; cam.sensor_width=36
    sc.camera=co; l=bpy.data.lights.new('s','SUN'); l.energy=sun; l.angle=.35; lo=bpy.data.objects.new('s',l); sc.collection.objects.link(lo)
    up=Vector((0,0,1)); right=Vector(tuple(np.cross(-d,A([0,0,1])))); ld=Vector(tuple(d))*1.0+up*.9-right*.7; lo.rotation_euler=ld.to_track_quat('Z','Y').to_euler()
    sc.render.resolution_x=W; sc.render.resolution_y=H; sc.render.filepath=fn; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(co); bpy.data.objects.remove(lo)
