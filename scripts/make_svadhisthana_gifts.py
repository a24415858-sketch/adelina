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
VOICE=ROOT/'assets/svadhisthana-gifts-voice.mp3'
DATA=json.loads((ROOT/'assets/svadhisthana-gifts-source.json').read_text())
VIDEO=ROOT/'documents/Video_podarki_po_svadkhistane.mp4'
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
 slides=[('Какой подарок','порадует именно тебя?'),('Твоя Свадхистана','подскажет, что приносит радость'),('3 энергия','украшение или SPA'),('9 энергия','уютный домик или любимая книга'),('15 энергия','парфюм или гастрономический ужин'),('Напиши дату рождения','в комментариях — я подскажу твои энергии')]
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

# Reflow source text without using images from the supplied PDF.
pdfmetrics.registerFont(TTFont('Mont',str(FONT)))
pdfmetrics.registerFont(TTFont('Corm',str(SERIF)))
W,H=A4; ink=HexColor('#3e4f5d');muted=HexColor('#77838a');goldpdf=HexColor('#a78d59')
body=ParagraphStyle('body',fontName='Mont',fontSize=11.2,leading=17,textColor=ink)
small=ParagraphStyle('small',parent=body,fontSize=10.2,leading=15.5)
c=canvas.Canvas(str(PDF),pagesize=A4,pageCompression=1);c.setTitle('Подарки по Свадхистане');c.setAuthor('Lady Adelina')
img=Image.open(PHOTO);iw,ih=img.size

def bg(opacity):
 scale=max(W/iw,H/ih);c.drawImage(str(PHOTO),(W-iw*scale)/2,(H-ih*scale)/2,width=iw*scale,height=ih*scale)
 if opacity:
  c.saveState();c.setFillColor(HexColor('#ffffff'));c.setFillAlpha(opacity);c.rect(0,0,W,H,fill=1,stroke=0);c.restoreState()
def center(text,y,font,size,color=ink):c.setFillColor(color);c.setFont(font,size);c.drawCentredString(W/2,y,text)
def header(right):
 bg(.93);c.setFillColor(muted);c.setFont('Mont',8);c.drawString(52,H-39,'LADY ADELINA  /  НОВОГОДНИЙ ГАЙД');c.drawRightString(W-52,H-39,right)
 c.setStrokeColor(goldpdf);c.setLineWidth(.5);c.line(52,H-49,W-52,H-49);c.line(52,42,W-52,42)
 c.setFont('Mont',8);c.drawString(52,26,'Lady Adelina');c.drawRightString(W-52,26,str(c.getPageNumber()))
def para(txt,x,top,width,style=body):
 p=Paragraph(html.escape(txt),style);_,height=p.wrap(width,1000);p.drawOn(c,x,top-height);return top-height

def heading(text,top,size=34):c.setFillColor(ink);c.setFont('Corm',size);c.drawString(58,top-size,text)
# Image-forward cover, with a light wash to keep the heading readable.
bg(0)
c.saveState();c.setFillColor(HexColor('#ffffff'));c.setFillAlpha(.83);c.rect(0,H-174,W,174,fill=1,stroke=0);c.rect(0,0,W,52,fill=1,stroke=0);c.restoreState()
center('НОВОГОДНИЙ ГАЙД',H-32,'Mont',9)
center('Что подарить себе',H-84,'Corm',38)
center('по Свадхистане',H-125,'Corm',36)
center('Lady Adelina',19,'Corm',17);c.showPage()
# Introductory text from the provided guide.
header('ВСТУПЛЕНИЕ');heading('Вступление',H-87)
y=H-144
y=para('Всем привет, мои дорогие!',58,y,W-116)-19
y=para('В этом гайде я сделала акцент именно на подарок, который вернёт вам ощущение, вкус к жизни. Не очередной какой-то список дел, которые тебе нужно сделать для того, чтобы похудеть или стать лучше, а действительно кайфануть и вернуть себе всю ту энергию, которую, возможно, ты у себя забирала в течение года.',58,y,W-116)-19
y=para('Вот поэтому я подобрала разные подарки в зависимости от энергии на твоей Свадхистане.',58,y,W-116)-25
c.setStrokeColor(goldpdf);c.line(58,y,W-58,y);y-=28
c.setFillColor(ink);c.setFont('Corm',23);c.drawString(58,y,'Видео-послание')
y-=29;y=para('Нажми на скрепку ниже, чтобы открыть видео. Если вложение не открывается в твоём приложении, воспользуйся отдельным видеофайлом.',58,y,W-116,small)
attachment_point=(58,455)
c.showPage()
# One page per energy, preserving every gift and description.
for d in DATA:
 n=d['energy'];header(f'{n} ЭНЕРГИЯ');c.bookmarkPage(f'e{n}');c.addOutlineEntry(f'{n} энергия',f'e{n}',0,False)
 c.setFillColor(muted);c.setFont('Mont',9);c.drawString(58,H-90,'ПОДАРКИ ДЛЯ ТЕБЯ')
 heading(f'{n} энергия',H-104,37)
 y=para(d['description'],58,H-164,W-116)-30
 c.setStrokeColor(goldpdf);c.line(58,y,W-58,y);y-=29
 for i,gift in enumerate(d['gifts'],1):
  c.setFillColor(goldpdf);c.setFont('Corm',20);c.drawString(58,y-16,f'{i:02d}')
  y=para(gift,98,y,W-156,body)-15
 assert y>56,(n,y)
 c.showPage()
header('КАК ВЫБРАТЬ ПОДАРОК');heading('Как выбирать подарок,',H-86,30);heading('если на Свадхистане три энергии?',H-123,30)
y=H-180
for name,desc in [('Физика','Материальная вещь или телесное удовольствие'),('Энергия','Занятие, приключение, впечатление, творческий процесс'),('Эмоции','Атмосфера, встреча, переживание, желаемое внутреннее состояние')]:
 c.setFillColor(goldpdf);c.setFont('Corm',21);c.drawString(58,y-16,name)
 y=para(desc,175,y,W-233,small)-20
c.setStrokeColor(goldpdf);c.line(58,y,W-58,y);y-=20
example='Например, у девушки на Свадхистане 8, 15, 5. По восьмёрке она покупает себе украшения, которые давно хотела, по пятнадцатой энергии надевает красивый чувственный наряд и отправляется на гастрономический ужин, а по пятёрке завершает вечер походом в театр или глубоким разговором с интересным человеком.'
y=para(example,58,y,W-116,small)-15
y=para('Так можно собрать целый день удовольствий по собственной Матрице судьбы.',58,y,W-116,small)-20
c.setFillColor(ink);c.setFont('Corm',24);c.drawString(58,y-15,'С наступающим Новым годом!');assert y>95
c.showPage();c.save()
# Put the actual video inside the guide as an attachment on the intro page.
doc=fitz.open(PDF);page=doc[1];x,y=attachment_point
a=page.add_file_annot(fitz.Point(x,y),VIDEO.read_bytes(),filename=VIDEO.name,ufilename=VIDEO.name,desc='Видео о подарках по Свадхистане',icon='Paperclip')
a.set_rect(fitz.Rect(x,y,x+28,y+28));a.set_colors(stroke=(.80,.74,.60));a.update()
final=PDF.with_suffix('.tmp.pdf');doc.save(final,garbage=4,deflate=True);doc.close();final.replace(PDF)
print('Created',PDF,VIDEO)
