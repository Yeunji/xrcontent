from model import *
def clip(z,i0=0):
    import bmesh
    for o in OBJ[i0:]:
        bm=bmesh.new(); bm.from_mesh(o.data); g=bm.verts[:]+bm.edges[:]+bm.faces[:]
        bmesh.ops.bisect_plane(bm,geom=g,plane_co=(0,0,z),plane_no=(0,0,1),clear_inner=True); bm.to_mesh(o.data); bm.free()
O='/home/user/siren2/out/'
SIT=[(0,0,2.0),(0,.03,1.75),(0,.05,1.5),(0,-.03,1.27),(0,-.29,1.07),(0,-.55,.86),(0,-.70,.60),(0,-.78,.38),(0,-.90,.24)]
RISE=[(0,0,2.0),(0,.03,1.75),(0,.02,1.5),(0,-.02,1.25),(0,.03,.9),(.05,.12,.55),(.1,.2,.25)]
SING=[(0,0,2.0),(0,.06,1.76),(0,.09,1.5),(0,0,1.25),(-.06,-.10,.95),(-.20,.02,.62),(-.42,.10,.42),(-.66,.08,.38)]
DIVE=[(0,-.95,.62),(0,-.78,.86),(0,-.56,1.05),(0,-.30,1.18),(0,.10,1.26),(0,.45,1.44),(0,.62,1.80)]
def sit(arms=None,**k):
    if arms: return siren(SIT,arms=arms,finbend=.2,spread=.62,**k)
    siren(SIT,arms={-1:((.09,.02,-.27),(.12,.20,-.44),(-.1,.9,-.3)),1:((.12,-.05,-.27),(.17,.05,-.52),(.2,.5,-.8))},finbend=.2,spread=.62,**k)
def p_idle(expr='smile'): sit(expr=expr,headrot=(0,4,-8)); rock((0,.02,.70),.45,3,1.0)
def p_rise(): siren(RISE,tail=lambda s,u:(-.40*u**3.2,0,-.35*u**4),arms={-1:((.24,.06,-.13),(.43,.18,.06),(.4,.2,.9)),1:((.24,.06,-.13),(.43,.18,.06),(.4,.2,.9))},expr='neutral',headrot=(-6,0,0)); clip(.66); swirl((.04,.08,.62),.6)
def p_sing(): siren(SING,arms={-1:((.05,.10,-.26),(-.06,.27,-.12),(-.7,.3,.5)),1:((.20,.18,-.02),(.32,.42,.10),(.4,.8,.3))},expr='sing',headrot=(-12,-6,0),finbend=.2)
def p_dive(): siren(DIVE,arms={-1:((.0,.06,.27),(-.08,.08,.52),(-.1,.05,1)),1:((.0,.06,.27),(-.08,.08,.52),(-.1,.05,1))},expr='neutral',headrot=(-14,0,0),front=(0,-.6,-.8),finbend=.3); clip(.62); swirl((0,-.92,.58),.55)
