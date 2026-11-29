import sys,glob
from PIL import Image, ImageDraw
files=sys.argv[2:]; out=sys.argv[1]
w,h=270,480; cols=min(4,len(files)); rows=-(-len(files)//cols)
S=Image.new('RGB',(cols*w,rows*h),'gray')
for i,f in enumerate(files):
    im=Image.open(f).resize((w,h)); d=ImageDraw.Draw(im); d.text((5,5),f.split('/')[-1],fill='yellow'); S.paste(im,((i%cols)*w,(i//cols)*h))
S.save(out)
