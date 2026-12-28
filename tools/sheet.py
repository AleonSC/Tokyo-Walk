import sys; from PIL import Image
n=sys.argv[2:]; ims=[Image.open(f'out/shots/{k}.jpg') for k in n]; w,h=ims[0].size; c=2 if len(n)<=4 else 3; r=-(-len(n)//c); s=Image.new('RGB',(w*c,h*r)); [s.paste(i,((k%c)*w,(k//c)*h)) for k,i in enumerate(ims)]; s.thumbnail((2000,2000)); s.save(sys.argv[1],quality=88)
