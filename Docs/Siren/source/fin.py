from PIL import Image,ImageDraw
import numpy as np
y,x=np.mgrid[0:600,0:600]/600.; u=1-y
a=np.array([30,128,118.]);b=np.array([72,178,166.]);c=np.array([246,234,206.])
g=np.clip((u-.72)/.2,0,1)[...,None]; im=(a*(1-u[...,None])+b*u[...,None])*(1-g)+c*g
im=Image.fromarray(im.astype('uint8'));d=ImageDraw.Draw(im)
for i in range(1,10): d.line([(300+(i-5)*58,600),(300+(i-5)*62,0)],fill=(18,92,88),width=5)
im.save('tex/fin.png')
