from PIL import Image,ImageDraw,ImageFont
import math
from board import F,INK,BR,GR,BG,notes
PAPER=(253,251,245); RP=22; ROCK=(-9.6,1)
Rb=lambda w:min(38.4,max(29,31.5+3.6*math.sin(2*w+.9)+2.6*math.sin(3*w+2.2)+1.5*math.sin(5*w+.6)))
def phone(n,w,h,extra=None):
    i=Image.open(f'out/s_{n}.png').convert('RGBA'); b=Image.new('RGB',i.size,PAPER); b.paste(i,(0,0),i)
    if extra: extra(b)
    r=w/h; iw,ih=b.size
    if iw/ih>r: c=int(ih*r); b=b.crop(((iw-c)//2,0,(iw-c)//2+c,ih))
    else: c=int(iw/r); b=b.crop((0,(ih-c)//2,iw,(ih-c)//2+c))
    b=b.resize((w,h),Image.LANCZOS); o=Image.new('RGB',(w+36,h+36),BG); d=ImageDraw.Draw(o); d.rounded_rectangle((0,0,w+35,h+35),44,fill=(38,34,34)); m=Image.new('L',(w*2,h*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),56,fill=255); o.paste(b,(18,18),m.resize((w,h))); return o
def plan(sz,th=None,az=0,dist=70,tgt=(0,0),siren=None,lv=True,rock=True,cups=False,route=False,pov=True,labels=False):
    S=3; W=sz*S; im=Image.new('RGB',(W,W),BG); d=ImageDraw.Draw(im); s=W/ (108 if pov else 92); P=lambda x,y:(W/2+x*s,W/2-y*s)
    C=lambda x,y,r,**k:d.ellipse([*P(x-r,y+r),*P(x+r,y-r)],**k)
    if pov:
        a=math.radians(az); D=min(51,max(24,dist*.62)) ; vx,vy=tgt[0]*.5+math.sin(a)*D,tgt[1]*.5-math.cos(a)*D; vx=max(-50,min(50,vx)); vy=max(-49,min(50,vy))
    C(0,0,40,fill=PAPER,outline=INK,width=S*3)
    if lv: d.polygon([P(Rb(k*math.pi/90)*math.cos(k*math.pi/90),Rb(k*math.pi/90)*math.sin(k*math.pi/90)) for k in range(180)],fill=(160,216,222))
    if pov:
        dx,dy=tgt[0]-vx,tgt[1]-vy; b=math.atan2(dy,dx); lay=Image.new('L',im.size,0); L=ImageDraw.Draw(lay); L.polygon([P(vx,vy)]+[P(vx+math.cos(b+g)*58,vy+math.sin(b+g)*58) for g in(-.42,-.2,0,.2,.42)],fill=70); im.paste(BR,(0,0),lay); d=ImageDraw.Draw(im)
    if route:
        for k in range(0,360,9):
            q0,q1=math.radians(k),math.radians(k+5); d.line([P(RP*math.cos(q0),RP*math.sin(q0)),P(RP*math.cos(q1),RP*math.sin(q1))],fill=(120,62,34),width=S*4)
    if rock:
        for x,y,r in((-10.2,1,7.2),(-14,-4.6,4.9),(-10.2,9.6,4.9),(-7.4,-7.6,3.4),(-16.2,5.6,4)): C(x,y,r,fill=(140,132,128))
    C(0,0,4.6,fill=PAPER,outline=INK,width=S*3)
    if th is not None:
        a=math.radians(th); x,y=RP*math.cos(a),RP*math.sin(a); tx,ty=-math.sin(a),math.cos(a); nx,ny=math.cos(a),math.sin(a)
        pts=[]
        for k in range(41):
            u=k/20-1 if k<=20 else 1-(k-20)/10; sg=1 if k<=20 else -1; wd=2.8*(1-abs(u)**2.4); pts.append(P(x+tx*u*12+nx*sg*wd,y+ty*u*12+ny*sg*wd))
        d.polygon(pts,fill=(150,82,46)); 
        if not route: 
            e=P(x+tx*17,y+ty*17); f1=P(x+tx*13.5+nx*2,y+ty*13.5+ny*2); f2=P(x+tx*13.5-nx*2,y+ty*13.5-ny*2); d.polygon([e,f1,f2],fill=(150,82,46))
    if siren: C(*siren,2.3,fill=(200,72,32),outline=(255,255,255),width=S*2)
    if pov: C(vx,vy,3.0,fill=INK)
    return im.resize((sz,sz),Image.LANCZOS)
SR=(-9.6,1)
CUT=[
('1','컵을 비춘다',dict(th=None,az=0,dist=66,lv=False,rock=False),('자리에 앉아 컵 그림을 비춘다','아직 없음','카페 소리','없음','그림을 알아보면')),
('2','파도가 밀려온다',dict(th=150,az=0,dist=80,rock=False),('탁자 전체가 보이게 물러난다','아직 숨어 있다. 뒤에서 배가 온다','파도 소리, 노 소리','컵 둘레 60cm 안팎, 가장자리는 들쭉날쭉하게','파도가 다 펼쳐지면')),
('3','배 밑을 지난다',dict(th=-112,az=-10,dist=40,tgt=(-8.6,-22),siren=(-10.6,-25)),('물속을 내려다본다','배 밑으로 헤엄쳐 빠져나온다','물속 울림','물속, 몸길이 약 4cm','관객이 내려다보거나 3초 뒤')),
('4','손님이다!',dict(th=-62,az=-8,dist=45,tgt=(-4,-14),siren=(-9.5,-20.5)),('물 위로 나온 얼굴을 따라간다','쏙 나와 배를 보고 신이 난다','첨벙, 짧은 탄성','배 옆 물 위','2초 뒤')),
('5','크흠',dict(th=-70,az=-4,dist=40,tgt=(-7,1),siren=SR,cups=True),('궁금해서 폰을 가까이 댄다','바위 꼭대기에 앉아 목을 가다듬는다','크흠','바위 위, 높이 약 17cm. 컵보다 5cm 높다','가까이 오거나 4초 뒤')),
('6m','노래한다',dict(th=-48,az=0,dist=80,siren=SR,cups=True),('뒤로 물러나 전체를 본다','배를 따라 몸을 돌리며 노래한다','세이렌 쪽에서 들리는 노래','바위 둘레에 커피 3잔','배가 반 바퀴 돌면')),
('7','밀랍으로 막은 귀',dict(th=-25,az=54,dist=52,tgt=(5,-4),siren=SR,cups=True),('옆으로 돌아 배에 다가간다','뒤쪽 바위에서 계속 부른다','배에 다가가면 노래가 먹먹해진다','배 길이 26cm, 선원 약 3cm','배가 지나가면')),
('8','아, 그냥 가네',dict(th=68,az=8,dist=48,tgt=(-2.5,2),siren=SR,cups=True),('배가 가는 쪽을 따라 본다','커피를 든 채 배를 바라본다','파도, 한숨','배는 컵 뒤로 멀어진다','3초 뒤')),
('9','너는 들리지?',dict(th=80,az=0,dist=38,tgt=(-7,1),siren=SR,cups=True),('어디에 서 있어도 된다','폰이 있는 쪽으로 돌아앉아 컵을 내민다','노래가 다시 또렷하다','바위 위, 관객과 약 15cm','체험 끝, 사진 찍기'))]
TAG={'1':((735,315),(850,235)),'2':((712,300),(840,215)),'4':((758,95),(880,60)),'6m':((690,300),(800,205)),'7':((690,262),(850,130)),'8':((835,590),(960,650))}
def tag(b,n):
    if n not in TAG: return
    d=ImageDraw.Draw(b); p,q=TAG[n]; f=F(46,700); w=d.textlength('실물 컵',font=f); d.line([p,q],fill=INK,width=5); d.ellipse((p[0]-8,p[1]-8,p[0]+8,p[1]+8),fill=INK)
    d.rounded_rectangle((q[0]-4,q[1]-38,q[0]+w+40,q[1]+38),18,fill=(255,255,255),outline=INK,width=4); d.text((q[0]+18,q[1]-2),'실물 컵',font=f,fill=INK,anchor='lm')
def over(b,n):
    if n=='6m': notes(ImageDraw.Draw(b),((420,120,9),(365,165,12),(560,85,10),(620,135,8)))
    if n=='1': scan(b)
    tag(b,n)
NAMES=('관객','세이렌','소리','자리','다음')
def board():
    W,H=3840,3190; im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    d.text((100,50),'세이렌의 커피 한 잔',font=F(96,800),fill=INK); d.text((1010,94),'AR 스토리보드',font=F(48,500),fill=BR)
    d.text((3740,58),'현실은 선, 가상은 색. 흰 컵은 탁자에 놓인 실물 컵이다.',font=F(38),fill=INK,anchor='ra'); d.text((3740,112),'왼쪽은 폰 화면, 오른쪽은 위에서 본 관객의 자리. 관객은 언제든 다른 쪽에서 볼 수 있다.',font=F(34),fill=GR,anchor='ra')
    for i,(n,t,pl,f) in enumerate(CUT):
        x=100+(i%3)*1230; y=220+(i//3)*985
        im.paste(phone(n,800,470,lambda b,n=n:over(b,n)),(x,y)); im.paste(plan(330,**pl),(x+850,y+90))
        yy=y+530; d.text((x,yy),str(i+1),font=F(52,800),fill=BR); d.text((x+52,yy+2),t,font=F(48,700),fill=INK)
        if i==8: d.text((x+1170,yy+12),'결말 제안',font=F(34,600),fill=BR,anchor='ra')
        for k,(a,b) in enumerate(zip(NAMES,f)):
            d.text((x,yy+82+k*56),a,font=F(33,700),fill=BR); d.text((x+130,yy+82+k*56),b,font=F(33),fill=INK); assert d.textlength(b,font=F(33))<1040,b
    im.save('out/arboard.png')
def scan(b):
    d=ImageDraw.Draw(b); cx,cy=640,420; s=58
    for sx in(-1,1):
        for sy in(-1,1): d.line([(cx+sx*s,cy+sy*(s-28)),(cx+sx*s,cy+sy*s),(cx+sx*(s-28),cy+sy*s)],fill=BR,width=7)
def stage():
    W,H=3840,2160; im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    d.text((100,50),'어느 쪽에서 봐도 보이는 무대',font=F(92,800),fill=INK); d.text((3740,94),'같은 순간(6번 노래한다)을 네 방향에서 본 모습',font=F(40),fill=GR,anchor='ra')
    for k,(n,t) in enumerate((('6','앞'),('6R','오른쪽'),('6B','뒤'),('6L','왼쪽'))):
        x=1290+(k%2)*1240; y=220+(k//2)*840; im.paste(phone(n,1160,680),(x,y)); d.rounded_rectangle((x+44,y+44,x+44+d.textlength(t,font=F(44,700))+48,y+118),20,fill=BR); d.text((x+68,y+50),t,font=F(44,700),fill=(255,255,255))
    im.paste(plan(1080,th=-48,siren=SR,route=True,pov=False),(100,230)); T=lambda x,y,t,a='mm',c=INK,s=36,w=600:d.text((x,y),t,font=F(s,w),fill=c,anchor=a)
    c=(640,770); T(c[0],c[1]+500,'앞'); T(c[0],c[1]-500,'뒤'); T(c[0]-512,c[1],'왼쪽'); T(c[0]+530,c[1],'오른쪽'); T(c[0],c[1]+90,'컵',s=34); T(c[0]-60,c[1]-275,'배가 도는 길',c=(120,62,34),s=34)
    y=1360
    for a,b in (('세이렌','바위를 17cm로 키워 컵과 파도보다 높이 앉힌다'),('돛','돛을 감아 둔다. 펼친 돛은 세이렌을 가린다'),('배','컵 둘레를 한 바퀴 돌아 모두의 앞을 지난다'),('시선','노래할 때는 배를, 마지막에는 폰을 본다'),('파도','큰 파도도 세이렌보다 낮다. 끝은 탁자로 흘러내린다'),('소리','세이렌과 배에서 따로 나서 방향을 알려 준다')):
        d.text((100,y),a,font=F(36,700),fill=BR); d.text((250,y),b,font=F(35),fill=INK); assert 250+d.textlength(b,font=F(35))<1270,b; y+=70
    d.text((100,y+16),'확인: 배 위치 8곳, 높이 4단계, 방향 24곳, 모두 768개 시점',font=F(32,500),fill=GR); d.text((100,y+64),'바위에 앉은 세이렌이 768곳 모두에서 보였다.',font=F(32,500),fill=GR)
    d.text((1290,1960),'탁자는 지름 80cm, 바다는 폭 60cm 안팎으로 가정했다. 작은 탁자에서는 무대 전체를 함께 줄인다.',font=F(34),fill=GR)
    im.save('out/stage.png')
if __name__=='__main__': board(); stage()
