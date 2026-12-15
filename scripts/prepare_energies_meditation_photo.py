from pathlib import Path
from PIL import Image,ImageFilter
import numpy as np,cv2
R=Path(__file__).resolve().parents[1]
im=Image.open(R/'assets/energies-meditation-photo.webp').convert('RGB'); im=im.resize((592,1048),Image.Resampling.LANCZOS)
rgb=np.asarray(im);h,w=rgb.shape[:2]
poly=np.array([(322,242),(360,242),(410,248),(446,275),(470,320),(488,370),(530,390),(591,412),(591,458),(520,440),(491,427),(499,502),(590,559),(591,604),(536,575),(510,560),(520,650),(575,713),(560,764),(510,757),(489,730),(480,759),(501,812),(516,875),(503,922),(477,947),(400,957),(367,983),(279,988),(240,967),(183,953),(88,942),(65,922),(69,899),(41,872),(35,829),(44,797),(83,775),(124,769),(185,771),(224,781),(243,708),(251,640),(256,539),(264,480),(285,461),(319,448),(325,424),(306,412),(289,402),(277,384),(283,360),(282,339),(286,320),(292,299),(305,274)],np.int32)
seed=np.zeros((h,w),np.uint8);cv2.fillPoly(seed,[poly],255)
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(35,35));outer=cv2.dilate(seed,k)
mask=np.full((h,w),cv2.GC_PR_BGD,np.uint8);mask[seed>0]=cv2.GC_PR_FGD;mask[outer==0]=cv2.GC_BGD
fg=np.zeros((h,w),np.uint8)
for center,axes in [((361,330),(55,70)),((410,390),(40,65)),((375,583),(83,120)),((330,710),(40,95)),((400,855),(84,70)),((150,845),(68,32)),((225,877),(32,27))]:cv2.ellipse(fg,center,axes,0,0,360,255,-1)
mask[fg>0]=cv2.GC_FGD
cv2.grabCut(cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR),mask,None,np.zeros((1,65),np.float64),np.zeros((1,65),np.float64),7,cv2.GC_INIT_WITH_MASK)
a=np.where((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD),255,0).astype('uint8')
num,labels,stats,_=cv2.connectedComponentsWithStats(a,8);a=np.where(labels==1+np.argmax(stats[1:,4]),255,0).astype('uint8')
# Suppress the blue sea left inside gaps between the arms and body.
# Hair and clothing are warm-toned, so this leaves the portrait intact.
colors=rgb.astype(np.float32)
blue=np.clip((colors[:,:,2]-colors[:,:,0]-4)/10,0,1)*np.clip((colors[:,:,2]-colors[:,:,1]-1)/6,0,1)
a=(a.astype(np.float32)*(1-blue)).astype('uint8')
a=np.asarray(Image.fromarray(a).filter(ImageFilter.GaussianBlur(.8))).copy()
# Ease the residual floor shadow into the cover background.
for y in range(965,1002):a[y]=(a[y].astype(float)*(1002-y)/37).astype('uint8')
# Fade cropped flyaway edges without a visible rectangular boundary.
for x in range(w-25,w):a[:,x]=(a[:,x].astype(float)*(w-1-x)/24).astype('uint8')
im.putalpha(Image.fromarray(a));im.crop((25,230,592,1002)).save(R/'assets/energies-meditation-photo-transparent.png')
