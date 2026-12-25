from pathlib import Path
from io import BytesIO
import math, subprocess, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter
import imageio_ffmpeg
import pymupdf as fitz
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parent.parent
BG=ROOT/'assets/leave-2026-user-background.jpeg'
VOICE=ROOT/'assets/leave-2026-intro-voice-guide.mp3'
VIDEO=ROOT/'documents/Video_poslanie_2026_zolotoy_shrift.mp4'
BASE=ROOT/'documents/Chto_ostavit_v_2026_fon_2026.pdf'
OUT=ROOT/'documents/Chto_ostavit_v_2026_s_video_zolotoy.pdf'
FF=imageio_ffmpeg.get_ffmpeg_exe()
DURATION=41
with tempfile.TemporaryDirectory() as tmp:
 tmp=Path(tmp)
 # Vertical cover uses the same image and visual language as the guide.
 image=ImageOps.fit(Image.open(BG).convert('RGB'),(720,1280),method=Image.Resampling.LANCZOS)
 bg=image.convert('RGBA'); wash=Image.new('RGBA',bg.size); d=ImageDraw.Draw(wash)
 for y in range(210):
  a=int(204 * min(1,max(0,(210-y)/65)))
  d.line((0,y,720,y),fill=(255,255,255,a),width=1)
 for y in range(1190,1280):
  a=int(155*min(1,(y-1190)/50)); d.line((0,y,720,y),fill=(255,255,255,a),width=1)
 bg=Image.alpha_composite(bg,wash); d=ImageDraw.Draw(bg)
 serif=lambda size: ImageFont.truetype(str(ROOT/'assets/CormorantGaramond.ttf'),size)
 sans=lambda size: ImageFont.truetype(str(ROOT/'assets/Montserrat-Regular.ttf'),size)
 def centered(draw,text,y,font,fill):
  draw.text((360,y),text,font=font,fill=fill,anchor='mt')
 centered(d,'ЛИЧНОЕ ПОСЛАНИЕ',36,sans(18),(107,77,22,255))
 centered(d,'Что оставить в 2026 году',79,serif(50),(107,77,22,255))
 centered(d,'Lady Adelina',1221,serif(27),(107,77,22,255))
 bg.convert('RGB').save(tmp/'background.png')
 # Short on-screen phrases complement, rather than replace, the full narration.
 slides=[('Остановись', 'и прислушайся к себе'),('Отпусти то,', 'что больше не помогает расти'),('Поблагодари себя', 'за пройденный путь'),('Открой послание', 'своей энергии'),('Впереди — новый год', 'и новые возможности быть собой'),('Забери гайд бесплатно', 'Напиши в комментариях 2027')]
 for i,(head,sub) in enumerate(slides):
  layer=Image.new('RGBA',(720,1280));draw=ImageDraw.Draw(layer,'RGBA')
  draw.rounded_rectangle((45,826,675,1012),radius=12,fill=(255,255,255,218))
  centered(draw,head,849,serif(49),(107,77,22,255))
  centered(draw,sub,926,sans(22),(107,77,22,255))
  layer.save(tmp/f'card{i}.png')
 # Original, quiet ambient bed synthesized specifically for this video.
 sr=44100; t=np.arange(sr*DURATION,dtype=np.float64)/sr
 music=np.zeros_like(t)
 chords=[(261.63,329.63,392.0),(220.,261.63,329.63),(174.61,220.,261.63),(196.,246.94,293.66)]
 for j,chord in enumerate(chords*2):
  start=j*4.5; local=t-start; env=np.maximum(0,np.minimum(1,local/1.5))*np.maximum(0,np.minimum(1,(5.8-local)/2.0));env[local<0]=0
  for f in chord:
   music+=.010*env*(np.sin(2*np.pi*f*t)+.18*np.sin(2*np.pi*(f*2)*t))
  bell=np.exp(-np.maximum(local,0)/2.0)*(local>=0)
  music+=.007*bell*np.sin(2*np.pi*chord[2]*2*t)
 music*=np.minimum(1,t/2)*np.minimum(1,np.maximum(0,(DURATION-t)/3))
 with wave.open(str(tmp/'music.wav'),'wb') as w:
  w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(music,-1,1)*32767).astype('<i2').tobytes())
 # Cross-fade each caption; motion is a gentle continuous zoom on the artwork.
 args=[FF,'-hide_banner','-loglevel','error','-y','-loop','1','-framerate','24','-i',str(tmp/'background.png')]
 for i in range(len(slides)): args+=['-loop','1','-framerate','24','-i',str(tmp/f'card{i}.png')]
 args+=['-i',str(VOICE),'-i',str(tmp/'music.wav')]
 starts=[0,7,14,21,27,32]
 filt=['[0:v]scale=760:1352,zoompan=z=\'min(zoom+0.00006,1.055)\':d=1:s=720x1280:fps=24,setsar=1[base]']
 prev='base'
 for i,start in enumerate(starts):
  dur=(starts[i+1] if i+1<len(starts) else DURATION)-start
  filt.append(f'[{i+1}:v]format=rgba,fade=t=in:st={start}:d=0.7:alpha=1,fade=t=out:st={start+dur-0.8}:d=0.8:alpha=1[card{i}]')
  filt.append(f'[{prev}][card{i}]overlay=0:0:enable=\'between(t,{start},{start+dur})\'[v{i}]');prev=f'v{i}'
 filt+=['[7:a]adelay=1000|1000,volume=1.0[voice]','[8:a]volume=0.48[bed]','[voice][bed]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]']
 args+=['-filter_complex',';'.join(filt),'-map',f'[{prev}]','-map','[a]','-t',str(DURATION),'-r','24','-c:v','libx264','-preset','veryfast','-crf','24','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(VIDEO)]
 subprocess.run(args,check=True)
 # Create a page that holds the actual MP4 as a PDF file-attachment annotation.
 W,H=A4; stream=BytesIO();c=canvas.Canvas(stream,pagesize=A4)
 iw,ih=Image.open(BG).size;scale=max(W/iw,H/ih);c.drawImage(str(BG),(W-iw*scale)/2,(H-ih*scale)/2,iw*scale,ih*scale)
 c.saveState();c.setFillColor(HexColor('#ffffff'));c.setFillAlpha(.90);c.rect(0,0,W,H,stroke=0,fill=1);c.restoreState()
 pdfmetrics.registerFont(TTFont('mont',str(ROOT/'assets/Montserrat-Regular.ttf')))
 pdfmetrics.registerFont(TTFont('corm',str(ROOT/'assets/CormorantGaramond.ttf')))
 ink=HexColor('#6b4d16'); muted=HexColor('#806b44');gold=HexColor('#b8a77f')
 def center(txt,y,font,size,color=ink): c.setFillColor(color);c.setFont(font,size);c.drawCentredString(W/2,y,txt)
 c.setStrokeColor(gold);c.line(52,H-50,W-52,H-50);c.line(52,43,W-52,43)
 center('LADY ADELINA  /  ЛИЧНОЕ ПОСЛАНИЕ',H-40,'mont',8,muted)
 center('Видео-послание',H-174,'corm',37)
 center('Оставь в прошлом то, что больше',H-224,'mont',12)
 center('не помогает тебе расти.',H-245,'mont',12)
 center('Нажми на значок скрепки ниже,',H-350,'mont',12)
 center('чтобы открыть видео.',H-371,'mont',12)
 center('Если видео не открывается, воспользуйся',H-490,'mont',10,muted)
 center('отдельным файлом, который приложен к гайду.',H-508,'mont',10,muted)
 center('Lady Adelina',27,'corm',13,muted);c.showPage();c.save();stream.seek(0)
 intro=fitz.open(stream=stream.getvalue(),filetype='pdf')
 page=intro[0];annot=page.add_file_annot(fitz.Point(W/2-18, H-420),VIDEO.read_bytes(),filename=VIDEO.name,ufilename=VIDEO.name,desc='Видео-послание 2026',icon='Paperclip')
 annot.set_rect(fitz.Rect(W/2-18,H-420,W/2+18,H-384));annot.set_colors(stroke=(0.75,0.81,0.84));annot.update()
 source=fitz.open(BASE); out=fitz.open();out.insert_pdf(source,from_page=0,to_page=0);out.insert_pdf(intro);out.insert_pdf(source,from_page=1,to_page=len(source)-1)
 out.set_toc([[level,title,page+1] for level,title,page in source.get_toc()]);out.set_metadata(source.metadata)
 out.save(OUT,garbage=4,deflate=True);out.close()
 print('Created',VIDEO,OUT)
