from pathlib import Path
from PIL import Image,ImageFilter
import numpy as np
R=Path(__file__).resolve().parents[1]
original=Image.open(R/'assets/energies-meditation-photo.webp').convert('RGB').resize((592,1048),Image.Resampling.LANCZOS)
cut=Image.open(R/'assets/energies-meditation-photo-transparent.png').convert('RGBA')
rgb=np.asarray(original,dtype=np.float32); alpha=np.asarray(cut.getchannel('A'),dtype=np.float32)/255
# Recover fine flyaway strands against the original sky using a per-row
# background colour estimate; keep the face and original pixels untouched.
warm=rgb[:,:,0]-rgb[:,:,2]
# In the flyaway region, use the original warm-toned strands rather than
# the old hard segmentation boundary. Blue / grey sea is made transparent.
xvalues=np.arange(592,dtype=np.float32)
for y in range(305,790):
    bound=float(np.interp(y,[305,400,500,600,700,789],[454,454,467,477,458,420]))
    weight=np.clip((xvalues-bound)/14,0,1)
    strand=np.clip((warm[y]-13)/30,0,1)
    cy=y-230
    current=alpha[cy,:]
    alpha[cy,:]=current*(1-weight[25:])+strand[25:]*weight[25:]
alpha_im=Image.fromarray(np.uint8(np.clip(alpha,0,1)*255)).filter(ImageFilter.GaussianBlur(.35))
# Gradually dissolve the image's right boundary.
a=np.array(alpha_im,dtype=np.float32)
for x in range(a.shape[1]-24,a.shape[1]):a[:,x]*=(a.shape[1]-1-x)/23
# Neutralise cool background colour that leaked into fine hair edges.
# Restrict this correction to the loose strands, never the face or body.
rgba=np.asarray(cut).copy()
region=rgba[75:560,440:,:3].astype(np.float32)
r,g,b=region[:,:,0],region[:,:,1],region[:,:,2]
spill=np.clip((b-r+3)/18,0,1)
region[:,:,1]=g*(1-spill)+np.minimum(g,r*.96)*spill
region[:,:,2]=b*(1-spill)+np.minimum(b,r*.86)*spill
rgba[75:560,440:,:3]=np.uint8(np.clip(region,0,255))
cut=Image.fromarray(rgba,'RGBA')
cut.putalpha(Image.fromarray(a.astype('uint8')))
cut.save(R/'assets/energies-meditation-photo-hair-refined.png')
