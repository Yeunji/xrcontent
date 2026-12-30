from PIL import Image,ImageDraw,ImageFont,ImageFilter
import math
INK=(48,38,34); BR=(158,81,32); GR=(120,108,98); BG=(248,243,233)
def F(s,w=400):
    f=ImageFont.truetype('kr.ttf',s); f.set_variation_by_axes([w]); return f
def L(n): return Image.open(f'out/c_{n}.png').convert('RGBA')
def sky(top,bot,h=520):
    b=Image.new('RGB',(1280,720)); d=ImageDraw.Draw(b)
    for y in range(720):
        u=min(1,y/h); d.line((0,y,1280,y),fill=tuple(int(a*(1-u)+c*u) for a,c in zip(top,bot)))
    return b
DAY=((158,206,214),(252,232,204)); SUN=((120,170,190),(250,204,160)); DUSK=((116,132,168),(244,186,150))
def scene(n,s): b=sky(*s); i=L(n); b.paste(i,(0,0),i); return b
def notes(d,P,c=(158,81,32)):
    for x,y,s in P:
        d.ellipse((x-s,y-s*.75,x+s,y+s*.75),fill=c); d.line((x+s*.85,y,x+s*.85,y-s*3.6),fill=c,width=max(3,int(s*.3))); d.line((x+s*.85,y-s*3.6,x+s*2.1,y-s*2.7),fill=c,width=max(4,int(s*.5)))
def bubble(im,x,y,t,tail,s=46):
    d=ImageDraw.Draw(im); f=F(s,700); w=d.textlength(t,font=f); h=s*1.9; X0,X1=x-w/2-34,x+w/2+34
    tx,ty=tail; bx=max(X0+40,min(X1-40,tx))
    for o,c in((5,INK),(0,(255,253,248))):
        d.rounded_rectangle((X0-o,y-h/2-o,X1+o,y+h/2+o),34,fill=c); yb=y+h/2 if ty>y else y-h/2; sg=1 if ty>y else -1
        d.polygon([(bx-20-o,yb-sg*4),(bx+20+o,yb-sg*4),(tx,ty+sg*o*1.6)],fill=c)
    d.text((x,y),t,font=f,fill=INK,anchor='mm')
def cuts():
    C=[]
    a=scene('1',DAY); out=a.filter(ImageFilter.GaussianBlur(5)); out=Image.blend(out,Image.new('RGB',a.size,(70,58,50)),.35)
    inn=Image.blend(a,Image.new('RGB',a.size,(255,255,255)),.06); m=Image.new('L',a.size,0); d=ImageDraw.Draw(m); B=(430,40,850,690); d.rounded_rectangle(B,40,fill=255)
    out2=out.copy(); d=ImageDraw.Draw(out2); d.rounded_rectangle((B[0]-18,B[1]-18,B[2]+18,B[3]+18),56,fill=(34,32,34)); out2.paste(inn,(0,0),m)
    gl=Image.new('L',(320,180),0); g=ImageDraw.Draw(gl); g.ellipse((160-38,96-38,160+38,96+38),outline=255,width=5); gl=gl.filter(ImageFilter.GaussianBlur(4)).resize((1280,720)).point(lambda v:min(255,v*3)); out2.paste((255,232,150),(0,0),gl)
    d=ImageDraw.Draw(out2); s=130; cx,cy=640,384
    for sx in(-1,1):
        for sy in(-1,1): d.line([(cx+sx*s,cy+sy*(s-42)),(cx+sx*s,cy+sy*s),(cx+sx*(s-42),cy+sy*s)],fill=(255,255,255),width=8)
    C.append(out2)
    # 2 : from above
    b=Image.new('RGB',(1280,720),(48,142,156)); d=ImageDraw.Draw(b)
    import random; r=random.Random(3)
    lay=Image.new('L',(1280,720),0); l=ImageDraw.Draw(lay)
    for k in range(9):
        x,y=r.randint(-100,1200),r.randint(0,720); pts=[]
        for q in range(40): w=2*math.pi*q/40; pts.append((x+math.cos(w)*(230+60*math.sin(3*w+k)),y+math.sin(w)*(46+16*math.sin(2*w+k))))
        l.polygon(pts,fill=255)
    b=Image.composite(Image.new('RGB',b.size,(76,170,178)),b,lay.filter(ImageFilter.GaussianBlur(3)))
    s_=L('2s').rotate(0); al=s_.split()[3]; tint=Image.blend(s_.convert('RGB'),Image.new('RGB',s_.size,(16,58,84)),.62); b.paste(tint,(0,0),al.point(lambda v:int(v*.93)))
    b.paste(Image.composite(Image.new('RGB',b.size,(76,170,178)),b,lay.filter(ImageFilter.GaussianBlur(3))),(0,0),lay.point(lambda v:int(v*.18)))
    sh=L('2b'); shadow=Image.new('L',b.size,0); shadow.paste(sh.split()[3],(-26,30)); b.paste((14,60,76),(0,0),shadow.filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.5))); b.paste(sh,(0,0),sh); C.append(b)
    a=scene('3',DAY); C.append(a)
    C.append(scene('4',DAY)); a=scene('5',DAY); C.append(a); a=scene('6',SUN); notes(ImageDraw.Draw(a),((400,230,13),(450,180,16),(130,220,14),(80,170,11))); C.append(a)
    a=scene('7',SUN); C.append(a); C.append(scene('8',DUSK)); C.append(scene('9',DUSK)); return C
T=[('컵을 비춘다','관객이 폰으로 컵 그림을 비추면 그림이 빛나고 바다가 열린다.','물방울 소리'),
('배 밑을 지난다','물속을 헤엄치던 세이렌이 머리 위로 지나가는 배를 발견한다.','물속 울림, 노 젓는 소리'),
('손님이다!','신이 나서 얼굴만 쏙 내민다. 배에 사람이 잔뜩 있다.','첨벙, 짧은 탄성'),
('바위에 자리 잡기','급히 바위에 올라앉아 머리를 매만진다. 두 꼬리가 들썩인다.','물 튀는 소리'),
('크흠','눈을 감고 목을 가다듬는다. 잠깐 조용해진다.','크흠'),
('노래한다','컵을 차려 놓고 두 팔을 벌려 노래한다. 같이 커피 마시자는 노래다.','세이렌의 노래'),
('밀랍으로 막은 귀','선원들은 귀를 막고 노만 젓는다. 돛대에 묶인 한 사람만 듣는다.','노래가 먹먹해진다'),
('아, 그냥 가네','배는 멀어지고, 차려 둔 커피만 남는다. 혼자 한 잔 든다.','파도, 한숨'),
('너는 들리지?','고개를 돌려 관객을 본다. 귀를 막지 않은 관객에게 컵을 내민다.','노래가 다시 또렷하게')]
if __name__=='__main__':
    C=cuts(); bubble(C[2],330,80,'어, 손님이다!',(330,150)) if 0 else None
    for i,c in enumerate(C): c.save(f'out/cut{i+1}.png')
    W=3840; cw,ch=1180,664; gx=50; im=Image.new('RGB',(W,3130),BG); d=ImageDraw.Draw(im)
    d.text((100,56),'세이렌의 커피 한 잔',font=F(96,800),fill=INK); d.text((1010,100),'AR 스토리보드 9컷',font=F(48,500),fill=BR)
    d.text((3740,96),'노래로 손님을 부르지만, 아무도 듣지 못한다. 폰을 든 당신만 빼고.',font=F(40),fill=INK,anchor='ra')
    for i,c in enumerate(C):
        x=100+(i%3)*(cw+gx); y=230+(i//3)*955; im.paste(c.resize((cw,ch),Image.LANCZOS),(x,y)); d.rectangle((x,y,x+cw,y+ch),outline=INK,width=4)
        d.text((x,y+ch+20),str(i+1),font=F(52,800),fill=BR); d.text((x+52,y+ch+22),T[i][0],font=F(48,700),fill=INK)
        if i==8: d.text((x+cw,y+ch+32),'결말 제안',font=F(34,600),fill=BR,anchor='ra')
        d.text((x,y+ch+98),T[i][1],font=F(35),fill=INK); d.text((x,y+ch+152),'소리: '+T[i][2],font=F(32),fill=GR)
        assert d.textlength(T[i][1],font=F(35))<=cw,(i,d.textlength(T[i][1],font=F(35)))
    im.save('out/board.png')
