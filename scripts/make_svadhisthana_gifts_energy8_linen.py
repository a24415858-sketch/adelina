from pathlib import Path
from io import BytesIO
import json, html, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageOps
import imageio_ffmpeg
import pymupdf as fitz
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

ROOT=Path(__file__).resolve().parent.parent
PHOTO=ROOT/'assets/svadhisthana-gifts-christmas.jpeg'
VOICE=ROOT/'assets/svadhisthana-gifts-voice-energy8-linen.mp3'
DATA=json.loads((ROOT/'assets/svadhisthana-gifts-source.json').read_text())
VIDEO=ROOT/'documents/Video_podarki_po_svadkhistane_8_ukrashenie.mp4'
PDF=ROOT/'documents/Podarki_po_svadkhistane_Lady_Adelina.pdf'
FONT=ROOT/'assets/Montserrat-Regular.ttf'; SERIF=ROOT/'assets/CormorantGaramond.ttf'
assert [d['energy'] for d in DATA]==list(range(3,23)) and all(len(d['gifts'])==6 for d in DATA)

# Create a vertical, quiet video: narration only, no music.
with tempfile.TemporaryDirectory() as td:
 tmp=Path(td); Wv,Hv=720,1280
 bg=ImageOps.fit(Image.open(PHOTO).convert('RGB'),(Wv,Hv),method=Image.Resampling.LANCZOS).convert('RGBA')
 wash=Image.new('RGBA',(Wv,Hv));d=ImageDraw.Draw(wash)
 for y in range(205):
  alpha=int(210*min(1,max(0,(205-y)/70)))
  d.line((0,y,Wv,y),fill=(255,255,255,alpha))
 for y in range(1185,1280):
  alpha=int(185*min(1,(y-1185)/50));d.line((0,y,Wv,y),fill=(255,255,255,alpha))
 bg=Image.alpha_composite(bg,wash);d=ImageDraw.Draw(bg)
 serif=lambda sz:ImageFont.truetype(str(SERIF),sz)
 sans=lambda sz:ImageFont.truetype(str(FONT),sz)
 gold=(103,73,23,255)
 def centered(draw,text,y,font,fill=gold): draw.text((360,y),text,font=font,fill=fill,anchor='mt')
 centered(d,'LADY ADELINA',35,sans(18))
 centered(d,'Подарки по Свадхистане',79,serif(48))
 centered(d,'Lady Adelina',1223,serif(26))
 bg.convert('RGB').save(tmp/'background.png')
 slides=[('Какой подарок','порадует именно тебя?'),('Твоя Свадхистана','подскажет, что приносит радость'),('3 энергия','украшение или SPA'),('9 энергия','уютный домик или любимая книга'),('8 энергия','украшение с гравировкой или постельное бельё'),('Напиши дату рождения','в комментариях — я подскажу твои энергии')]
 for i,(heading,sub) in enumerate(slides):
  layer=Image.new('RGBA',(Wv,Hv));d=ImageDraw.Draw(layer)
  d.rounded_rectangle((36,821,684,1013),radius=12,fill=(255,255,255,224))
  centered(d,heading,848,serif(49));centered(d,sub,929,sans(20))
  layer.save(tmp/f'card{i}.png')
 ff=imageio_ffmpeg.get_ffmpeg_exe(); duration=36
 args=[ff,'-hide_banner','-loglevel','error','-y','-loop','1','-framerate','24','-i',str(tmp/'background.png')]
 for i in range(len(slides)):args+=['-loop','1','-framerate','24','-i',str(tmp/f'card{i}.png')]
 args+=['-i',str(VOICE)]
 starts=[0,4,14,18,22,27]
 filters=["[0:v]scale=760:1352,zoompan=z='min(zoom+0.00006,1.055)':d=1:s=720x1280:fps=24,setsar=1[base]"]
 prev='base'
 for i,start in enumerate(starts):
  end=starts[i+1] if i+1<len(starts) else duration
  filters.append(f'[{i+1}:v]format=rgba,fade=t=in:st={start}:d=0.6:alpha=1,fade=t=out:st={end-.7}:d=0.7:alpha=1[card{i}]')
  filters.append(f"[{prev}][card{i}]overlay=0:0:enable='between(t,{start},{end})'[v{i}]");prev=f'v{i}'
 filters.append('[7:a]adelay=200|200,apad,atrim=duration=36[a]')
 args+=['-filter_complex',';'.join(filters),'-map',f'[{prev}]','-map','[a]','-t',str(duration),'-r','24','-c:v','libx264','-preset','veryfast','-crf','24','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(VIDEO)]
 subprocess.run(args,check=True)


# Replace only the video attachment; the guide text and design stay unchanged.
source=ROOT/'documents/Podarki_po_svadkhistane_bez_vstupleniya.pdf'
target=ROOT/'documents/Podarki_po_svadkhistane_video_8_ukrashenie.pdf'
doc=fitz.open(source)
for name in doc.embfile_names(): doc.embfile_del(name)
doc.embfile_add(VIDEO.name,VIDEO.read_bytes(),filename=VIDEO.name,ufilename=VIDEO.name,desc='Видео о подарках по Свадхистане')
doc.save(target,garbage=4,deflate=True);doc.close()
print('Created',VIDEO,target)
