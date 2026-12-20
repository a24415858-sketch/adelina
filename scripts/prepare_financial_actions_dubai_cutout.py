from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageFilter
R=Path(__file__).resolve().parents[1]
im=Image.open(R/'assets/financial-actions-dubai-portrait.jpeg').convert('RGB')
rgb=np.asarray(im);h,w=rgb.shape[:2]
# Preserve the original portrait; identify the silhouette including hair and handbag.
poly=np.array([(146,220),(158,219),(171,225),(181,236),(184,252),(192,268),(200,281),(205,297),(211,315),(214,330),(219,354),(220,376),(220,394),(222,418),(225,441),(220,467),(217,486),(214,509),(220,533),(225,560),(232,590),(231,624),(39,624),(43,590),(46,559),(48,534),(50,511),(51,486),(51,457),(49,432),(49,397),(51,368),(53,341),(57,321),(70,314),(85,312),(101,310),(111,300),(118,289),(121,274),(124,258),(128,241),(136,227)],np.int32)
seed=np.zeros((h,w),np.uint8);cv2.fillPoly(seed,[poly],255)
k=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
outer=cv2.dilate(seed,k(7));inner=cv2.erode(seed,k(33))
mask=np.full((h,w),cv2.GC_PR_BGD,np.uint8);mask[seed>0]=cv2.GC_PR_FGD;mask[outer==0]=cv2.GC_BGD;mask[inner>0]=cv2.GC_FGD
cv2.grabCut(cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR),mask,None,np.zeros((1,65),np.float64),np.zeros((1,65),np.float64),8,cv2.GC_INIT_WITH_MASK)
a=np.where((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD),255,0).astype('uint8')
num,lab,stats,_=cv2.connectedComponentsWithStats(a,8);a=np.where(lab==1+np.argmax(stats[1:,4]),255,0).astype('uint8')
a=np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(.5))).copy()
for y in range(570,625):a[y]=(a[y].astype(float)*(624-y)/54).astype('uint8')
im.putalpha(Image.fromarray(a))
# A high-resolution export preserves the original photo; scaling cannot add lost detail.
im=im.crop((28,208,250,625));im=im.resize((888,1668),Image.Resampling.LANCZOS)
im.save(R/'assets/financial-actions-dubai-portrait-cutout.png')
