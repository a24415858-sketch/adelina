from pathlib import Path
import html,re
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from PIL import Image
from io import BytesIO
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/'assets/what_to_leave_2026_user_text.md'
OUT=ROOT/'documents/Chto_ostavit_v_2026_fon_2026.pdf'
BACKGROUND=ROOT/'assets/leave-2026-user-background.jpeg'
pdfmetrics.registerFont(TTFont('Montserrat',str(ROOT/'assets/Montserrat-Regular.ttf')))
pdfmetrics.registerFont(TTFont('Cormorant',str(ROOT/'assets/CormorantGaramond.ttf')))
chunks=re.split(r'(?m)^## (\d+) энергия — ',SOURCE.read_text());assert len(chunks)==45
entries=[]
for i in range(22):
 n=int(chunks[1+2*i]);part=chunks[2+2*i].strip();lines=part.split('\n',1)
 assert n==i+1
 title=lines[0];raw=lines[1].strip().split('\n\n')
 assert raw[-1].startswith('**В 2027 год забери:** ')
 assert all(not t.startswith('**В 2027') for t in raw[:-1])
 entries.append((n,title,raw[:-1],raw[-1].replace('**В 2027 год забери:** ','',1)))
W,H=A4
ink=HexColor('#31475a');muted=HexColor('#718693');gold=HexColor('#b8a77f');paper=HexColor('#f7f8f8');navy=HexColor('#354c60');white=HexColor('#fafafa')
c=canvas.Canvas(str(OUT),pagesize=A4,pageCompression=1)
c.setTitle('Что оставить в 2026 году по своей энергии');c.setAuthor('Lady Adelina')
body=ParagraphStyle('body',fontName='Montserrat',fontSize=11.25,leading=17.5,textColor=ink,allowWidows=0,allowOrphans=0)
title_style=ParagraphStyle('title',fontName='Cormorant',fontSize=27.5,leading=29,textColor=ink)
end_style=ParagraphStyle('end',parent=body,fontSize=11.35,leading=17.5)
def para(txt,x,top,w,style):
 p=Paragraph(html.escape(txt),style);_,h=p.wrap(w,1000);p.drawOn(c,x,top-h);return top-h

def center(txt,y,font,size,color):
 c.setFillColor(color);c.setFont(font,size);c.drawCentredString(W/2,y,txt)

def background(opacity):
 image=ImageReader(str(BACKGROUND))
 iw,ih=image.getSize(); scale=max(W/iw,H/ih); dw,dh=iw*scale,ih*scale
 c.drawImage(image,(W-dw)/2,(H-dh)/2,width=dw,height=dh)
 c.saveState();c.setFillColor(HexColor('#ffffff'));c.setFillAlpha(opacity)
 c.rect(0,0,W,H,fill=1,stroke=0);c.restoreState()

def backdrop(page,n):
 background(.91)
 c.setFillColor(muted);c.setFont('Montserrat',8);c.drawString(52,H-40,'2026  /  ПОСЛАНИЕ ДЛЯ ТЕБЯ');c.drawRightString(W-52,H-40,f'{n} ЭНЕРГИЯ')
 c.setStrokeColor(gold);c.setLineWidth(.5);c.line(52,H-50,W-52,H-50);c.line(52,43,W-52,43)
 c.setFillColor(muted);c.setFont('Montserrat',8);c.drawString(52,27,'Lady Adelina');c.drawRightString(W-52,27,str(page))

# Cover keeps the original photograph visible, with a subtle panel for the title.
background(0)
overlay=Image.new('RGBA',(2,800))
for py in range(800):
 top=max(0,min(1,(150-py)/60)); bottom=max(0,min(1,(py-735)/45))
 alpha=round(200*max(top,bottom))
 for px in range(2): overlay.putpixel((px,py),(255,255,255,alpha))
buffer=BytesIO();overlay.save(buffer,format='PNG');buffer.seek(0)
c.drawImage(ImageReader(buffer),0,0,width=W,height=H,mask='auto')
center('ЛИЧНОЕ ПОСЛАНИЕ',H-25,'Montserrat',8,ink)
center('Что оставить в 2026 году',H-62,'Cormorant',33,ink)
center('по своей энергии  ·  и что забрать с собой в 2027',H-90,'Montserrat',9,ink)
center('Lady Adelina',20,'Cormorant',17,ink)
c.showPage()
for n,title,paragraphs,carry in entries:
 backdrop(n+1,n)
 c.bookmarkPage(f'e{n}');c.addOutlineEntry(f'{n} энергия — {title}',f'e{n}',0,False)
 c.setFillColor(muted);c.setFont('Montserrat',9);c.drawString(58,H-91,f'ЭНЕРГИЯ  {n:02d}')
 y=para(title[0].upper()+title[1:],58,H-108,W-116,title_style)-22
 for text in paragraphs:
  y=para(text,58,y,W-116,body)-14
 y-=3
 c.setStrokeColor(gold);c.setLineWidth(.65);c.line(58,y,W-58,y);y-=18
 c.setFillColor(ink);c.setFont('Cormorant',21);c.drawString(58,y-17,'В 2027 год забери:');y-=29
 y=para(carry,58,y,W-116,end_style)
 assert y>55,(n,y)
 c.showPage()
c.save()
print('Created',OUT,'—',len(entries)+1,'pages')
