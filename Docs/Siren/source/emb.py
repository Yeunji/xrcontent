from PIL import Image,ImageDraw
import numpy as np
i=np.array(Image.open('out/emb.png').convert('RGBA')).astype(int); r,g,b,a=[i[...,k] for k in range(4)]
G=(18,92,68); C=(248,242,228); out=np.zeros(i.shape[:2]+(3,),'uint8'); out[:]=G
lum=(r*3+g*6+b)//10; light=(a>128); out[light]=C
hair=(a>128)&(r>g*1.7)&(r>90); out[hair]=C; dark=(a>128)&(lum<40); out[dark]=G
cls=np.where(a<=128,0,np.where(hair,1,np.where((r>200)&(b>120),2,3)))
from scipy.ndimage import median_filter,binary_dilation
cls=median_filter(cls,9); ed=np.zeros(cls.shape,bool); ed[1:]|=cls[1:]!=cls[:-1]; ed[:,1:]|=cls[:,1:]!=cls[:,:-1]; out[binary_dilation(ed,iterations=4)&(a>128)]=G
im=Image.fromarray(out); im2=Image.new('RGB',(1000,1000),G); im2.paste(im.resize((960,960),Image.LANCZOS),(20,40)); d=ImageDraw.Draw(im2); d.ellipse((12,12,988,988),outline=C,width=22); im2.save('tex/emblem.png')
