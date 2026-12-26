from pathlib import Path
from io import BytesIO
import json, html
from PIL import Image
import pymupdf as fitz
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.utils import ImageReader

ROOT=Path(__file__).resolve().parent.parent
PHOTO=ROOT/'assets/svadhisthana-gifts-christmas.jpeg'
DATA=json.loads((ROOT/'assets/svadhisthana-gifts-source.json').read_text())
VIDEO=ROOT/'documents/Video_podarki_po_svadkhistane.mp4'
PDF=ROOT/'documents/Podarki_po_svadkhistane_bez_vstupleniya.pdf'
FONT=ROOT/'assets/Montserrat-Regular.ttf'; SERIF=ROOT/'assets/CormorantGaramond.ttf'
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
# Minimal cover: only the requested title over the supplied festive image.
bg(0)
overlay=Image.new('RGBA',(2,800))
for py in range(800):
 alpha=round(210*max(0,min(1,(165-py)/65)))
 for px in range(2): overlay.putpixel((px,py),(255,255,255,alpha))
buffer=BytesIO();overlay.save(buffer,format='PNG');buffer.seek(0)
c.drawImage(ImageReader(buffer),0,0,width=W,height=H,mask='auto')
center('Подарки по Свадхистане',H-90,'Corm',39)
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
# Keep the video as a document attachment without adding an introductory page.
doc=fitz.open(PDF)
doc.embfile_add('Video_podarki_po_svadkhistane.mp4',VIDEO.read_bytes(),filename=VIDEO.name,ufilename=VIDEO.name,desc='Видео о подарках по Свадхистане')
final=PDF.with_suffix('.tmp.pdf');doc.save(final,garbage=4,deflate=True);doc.close();final.replace(PDF)
print('Created',PDF)
