from pathlib import Path
from PIL import Image,ImageFilter
import numpy as np,cv2
R=Path(__file__).resolve().parents[1]
im=Image.open(R/'assets/muladhara-photo-collage-9467.png').convert('RGB').crop((0,0,509,509))
rgb=np.asarray(im);h,w=rgb.shape[:2]
poly=np.array([(126,0),(264,0),(325,12),(370,45),(395,82),(425,113),(444,150),(449,185),(481,213),(508,250),(508,508),(0,508),(0,470),(10,410),(24,350),(55,323),(75,305),(78,260),(76,225),(83,166),(98,106),(110,70)],np.int32)
seed=np.zeros((h,w),np.uint8);cv2.fillPoly(seed,[poly],255)
k=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
inner=cv2.erode(seed,k(33));outer=cv2.dilate(seed,k(45))
mask=np.full((h,w),cv2.GC_PR_BGD,np.uint8);mask[seed>0]=cv2.GC_PR_FGD;mask[outer==0]=cv2.GC_BGD;mask[inner>0]=cv2.GC_FGD
cv2.grabCut(cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR),mask,None,np.zeros((1,65),np.float64),np.zeros((1,65),np.float64),7,cv2.GC_INIT_WITH_MASK)
a=np.where((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD),255,0).astype('uint8')
num,labels,stats,_=cv2.connectedComponentsWithStats(a,8);a=np.where(labels==1+np.argmax(stats[1:,4]),255,0).astype('uint8')
a=np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(.8))).copy()
for y in range(h-85,h):a[y]=(a[y].astype(float)*(h-1-y)/84).astype('uint8')
for y in range(12):a[y]=(a[y].astype(float)*y/12).astype('uint8')
for x in range(w-28,w):a[:,x]=(a[:,x].astype(float)*(w-1-x)/27).astype('uint8')
im.putalpha(Image.fromarray(a));im.save(R/'assets/muladhara-photo-9467-first-transparent.png')
