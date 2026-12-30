import sys; sys.path.insert(0,'/home/user/siren2')
from poses import *
R=O+'r_'; q=sys.argv[1]
if q=='a':
    reset(); siren()
    for n,a in(('front',0),('q',28),('side',90),('back',180)): shoot(R+n+'.png',(0,0,1.32),a,0,3.0,1000,1200)
    # detail close-ups
    shoot(R+'crown.png',(0,-.02,2.68),25,8,.55,600,480)
    shoot(R+'cuff.png',(.78,0,1.835),20,10,.42,600,480)
    shoot(R+'fin.png',(.52,0,.40),12,0,.86,600,480)
    reset(); siren(dressed=False,expr='blank')
    for n,a in(('bf',0),('bs',90),('bb',180)): shoot(R+n+'.png',(0,0,1.25),a,0,2.95,700,900)
if q in('x','p'):
    for e in(('excited','closed') if q=='x' else ()):
        reset(); siren(expr=e,headrot=(0,0,0)); shoot(R+'x_'+e+'.png',(0,0,2.42),12,0,1.05,560,600)
    for n,fn,a,c,h in () if q=='x' else (('idle',p_idle,28,(.12,-.2,1.38),3.1),('rise',p_rise,15,(0,0,1.7),2.45),('sing',p_sing,-30,(-.2,0,1.22),3.7),('dive',p_dive,70,(0,-.38,1.22),2.45)):
        reset(); fn(); shoot(R+'p_'+n+'.png',c,a,6,h,800,800)
if q=='c':
    # siren ~7cm tall : 1 unit = 2.7cm ; ship 5.5 -> ~24cm
    reset(); p_idle(); e=bpy.data.objects.new('E',None); bpy.context.collection.objects.link(e)
    for o in OBJ: o.parent=e
    e.scale=(.55,)*3; e.location=(-5.3,-1,-.14); ship((0,0,0),5.5,0,furl=True)
    shoot(R+'scale.png',(-1.0,0,3.0),0,0,7.0,1500,900)
if q=='d':
    # siren's view: behind siren, ship passing
    reset(); sit(expr='sing',headrot=(0,0,12)); rock((0,.02,.70),.45,3,1.0)
    e=bpy.data.objects.new('E',None); bpy.context.collection.objects.link(e)
    for o in OBJ: o.parent=e
    e.location=(.95,1.2,-.35)
    ship((-3.6,-8.5,-.5),8.6,14,130,furl=True); rock((3.1,-2.6,.0),.75,11,1.1)
    for c,r,s in(((-3.6,-3.2,.1),.9,5),((-4.3,-2.5,.0),.6,8),((1.35,-4.4,.0),.8,9)): rock(c,r,s,1.1)
    # sea
    n=260; X=np.linspace(-1,1,n); X=40*np.sign(X)*abs(X)**2; Y=14-75*np.linspace(0,1,n)**2.2; v=[(x,y,(.045*math.sin(x*2.1+y*1.3)+.03*math.sin(y*3.7-x*1.1))*(1 if y>-9 else 0)) for y in Y for x in X]
    f=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(n-1) for j in range(n-1)]
    COL['sea']=(58,150,156); mesh('sea',v,f,mat('sea',rough=.35),ol=0)
    for t in range(3): tube('wake',[(-10.2-u*3,-10.2+(t-1)*(.4+u*.5)-u*.6,.07) for u in np.linspace(0,1,14)],[.035*(1-u)+.004 for u in np.linspace(0,1,14)],mat('foam'),f0=(0,0,1),ol=0)
    shoot(R+'pov.png',(-1.0,-.6,1.5),180-10,13,1,1500,1000,persp=(13.5,40))
if q=='g':
    reset(); siren()
    for o in OBJ: o.modifiers.clear(); 
    for o in OBJ: o.select_set(True)
    bpy.context.view_layer.objects.active=OBJ[0]
    print('TRIS',sum(len(p.vertices)-2 for o in OBJ for p in o.data.polygons))
