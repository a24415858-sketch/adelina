from pathlib import Path
from PIL import Image,ImageFilter
import numpy as np,cv2
R=Path(__file__).resolve().parents[1]
im=Image.open(R/'assets/muladhara-photo-collage-9467.png').convert('RGB').crop((0,514,509,1021))
rgb=np.asarray(im);h,w=rgb.shape[:2]
poly=np.array([(101,125),(118,75),(151,26),(180,6),(260,0),(315,7),(360,37),(382,82),(390,130),(405,170),(400,222),(410,260),(430,307),(455,370),(474,470),(477,506),(88,506),(91,460),(103,390),(104,310),(98,245),(99,180)],np.int32)
seed=np.zeros((h,w),np.uint8);cv2.fillPoly(seed,[poly],255)
k=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
inner=cv2.erode(seed,k(35));outer=cv2.dilate(seed,k(55))
mask=np.full((h,w),cv2.GC_PR_BGD,np.uint8);mask[seed>0]=cv2.GC_PR_FGD;mask[outer==0]=cv2.GC_BGD;mask[inner>0]=cv2.GC_FGD
cv2.grabCut(cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR),mask,None,np.zeros((1,65),np.float64),np.zeros((1,65),np.float64),7,cv2.GC_INIT_WITH_MASK)
a=np.where((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD),255,0).astype('uint8')
num,labels,stats,_=cv2.connectedComponentsWithStats(a,8);a=np.where(labels==1+np.argmax(stats[1:,4]),255,0).astype('uint8')
a=np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(.8))).copy()
for y in range(h-85,h):a[y]=(a[y].astype(float)*(h-1-y)/84).astype('uint8')
im.putalpha(Image.fromarray(a)); im.save(R/'assets/muladhara-photo-9467-transparent.png')
