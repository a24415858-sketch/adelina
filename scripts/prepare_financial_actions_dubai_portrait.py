from pathlib import Path
from PIL import Image,ImageFilter
import math
R=Path(__file__).resolve().parents[1]
im=Image.open(R/'assets/financial-actions-dubai-portrait.jpeg').convert('RGB')
w,h=im.size
mask=Image.new('L',(w,h))
pix=mask.load()
# Softly blend the complete original photograph into the page: no hard frame.
for y in range(h):
 for x in range(w):
  d=min(x,w-1-x,y,h-1-y)
  pix[x,y]=round(255*max(0,min(1,d/30)))
mask=mask.filter(ImageFilter.GaussianBlur(4))
im.putalpha(mask)
im.save(R/'assets/financial-actions-dubai-portrait-soft.png')
