from PIL import Image,ImageDraw,ImageFont
W,H=3840,3060; BG=(248,243,233); INK=(48,38,34); BR=(158,81,32); GR=(120,108,98)
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
def F(s,w=400):
    f=ImageFont.truetype('kr.ttf',s); f.set_variation_by_axes([w]); return f
def T(x,y,t,s=34,w=400,c=INK,a='la'): d.text((x,y),t,font=F(s,w),fill=c,anchor=a)
def I(n): return Image.open(f'out/r_{n}.png')
def put(i,x,y,h=None,trim=True,cx=None):
    if trim: i=i.crop(i.getbbox())
    if h: i=i.resize((round(i.width*h/i.height),h),Image.LANCZOS)
    if cx is not None:x=round(cx-i.width/2)
    im.paste(i,(int(x),int(y)),i); return i
def sec(x,y,t,x2): T(x,y,t,42,700,BR); d.line((x,y+66,x2,y+66),fill=(214,200,180),width=3)
T(100,60,'세이렌',104,800); T(440,112,'AR 캐릭터 시트',50,500,BR)
T(3740,74,'손님이 반가워 어쩔 줄 모르는 바다의 가수. 금방 신나고, 금방 서운해한다.',38,400,INK,'ra')
T(3740,130,'키 약 4cm, 선원과 비슷한 몸집',34,400,GR,'ra')
# turnaround
sec(100,235,'턴어라운드 (T포즈)',2640)
S=1.0; y0=335; px=lambda z:y0+600-(z-1.32)*400
for z,t in((2.76,'왕관'),(2.035,'턱'),(1.835,'어깨'),(1.40,'허리띠'),(.43,'꼬리 끝'),(.165,'지느러미')):
    y=px(z); d.line((190,y,2640,y),fill=(196,184,166),width=2); T(100,y-18,t,26,500,GR)
for n,cx,t in(('front',560,'앞'),('q',1260,'3/4'),('side',1760,'옆'),('back',2270,'뒤')):
    i=I(n); im.paste(i,(int(cx-500),y0),i); T(cx,1480,t,34,600,INK,'ma')
sec(2760,235,'몸 기본형',3740)
for n,cx,t in(('bf',2945,'앞'),('bs',3250,'옆'),('bb',3555,'뒤')):
    i=I(n); i=i.resize((476,612),Image.LANCZOS); im.paste(i,(int(cx-238),560),i); T(cx,1210,t,34,600,INK,'ma')
T(3250,1310,'머리카락, 왕관, 장신구를 뺀 상태.',30,400,GR,'ma'); T(3250,1354,'몸통은 목까지 덮는 옷으로 가립니다.',30,400,GR,'ma')
# expressions
Y=1660; sec(100,Y,'표정',2300)
for k,(n,t) in enumerate((('smile','미소'),('excited','신남'),('closed','크흠'),('sing','노래'),('sad','아쉬움'))):
    i=I('x_'+n).resize((430,461),Image.LANCZOS); x=100+k*442
    box=Image.new('RGB',(430,461),(238,230,214)); box.paste(i,(0,0),i); im.paste(box,(x,Y+90)); T(x+215,Y+568,t,34,600,INK,'ma')
sec(2400,Y,'세부와 색',3740)
for k,(n,t) in enumerate((('crown','산호와 키(배의 조타륜) 왕관'),('cuff','금팔찌'),('fin','꼬리지느러미'))):
    i=I(n).resize((430,344),Image.LANCZOS); x=2400+k*455
    box=Image.new('RGB',(430,344),(238,230,214)); box.paste(i,(0,0),i); im.paste(box,(x,Y+90)); T(x+215,Y+446,t,28,500,INK,'ma')
for k,(c,t) in enumerate((((22,104,78),'비늘'),((38,146,138),'지느러미'),((176,74,38),'머리'),((222,170,66),'금속'),((240,205,180),'피부'),((244,232,204),'크림'))):
    x=2400+k*226; d.rounded_rectangle((x,Y+505,x+200,Y+565),12,fill=c); T(x,Y+572,t+'  #%02X%02X%02X'%c,21,500,GR)
# poses
Y=2330; sec(100,Y,'동작',1700)
for k,(n,t) in enumerate((('idle','대기'),('rise','등장'),('sing','노래'),('dive','퇴장'))):
    i=I('p_'+n); i=i.crop(i.getbbox()); r=min(385/i.width,500/i.height); i=i.resize((round(i.width*r),round(i.height*r)),Image.LANCZOS)
    cx=295+k*400; im.paste(i,(round(cx-i.width/2),Y+600-i.height),i); T(cx,Y+620,t,34,600,INK,'ma')
sec(1800,Y,'크기 비교',2640)
i=I('scale'); k=.545; cm=1500/(7.0*1500/900)/2.92*k; bb=i.getbbox(); i=i.crop(bb); i=i.resize((round(i.width*k),round(i.height*k)),Image.LANCZOS); bot=Y+590; X=1860
for c in range(0,18):
    y=bot-c*cm; big=c%5==0
    if big: d.line((X,y,2640,y),fill=(222,210,190),width=2); T(X-12,y-18,str(c),26,500,GR,'ra')
    d.line((X,y,X+(26 if big else 14),y),fill=GR,width=3)
d.line((X,bot-17*cm,X,bot),fill=GR,width=3); im.paste(i,(2640-i.width+6,round(bot-i.height)),i)
print('siren/ship cm', i.width/cm, i.height/cm)
T(2220,Y+620,'세이렌 약 4cm, 배 길이 약 26cm',32,600,INK,'ma')
sec(2740,Y,'장면: 세이렌의 시점',3740)
p=I('pov'); bg=Image.new('RGB',p.size); b=ImageDraw.Draw(bg)
for y in range(p.height):
    u=min(1,y/430); b.line((0,y,p.width,y),fill=tuple(int(a*(1-u)+c*u) for a,c in zip((150,196,204),(250,226,196))))
bg.paste(p,(0,0),p); bg=bg.crop((0,130,1500,910)).resize((1000,520),Image.LANCZOS); im.paste(bg,(2740,Y+85))
T(3240,Y+620,'세이렌의 어깨 너머로 배가 지나간다',30,600,INK,'ma')
im.save('out/siren_sheet.png')
