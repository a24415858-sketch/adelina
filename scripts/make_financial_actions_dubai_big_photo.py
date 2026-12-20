from pathlib import Path
import re,html
from PIL import Image,ImageOps
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/'assets/financial-actions-user-text.md'
OUT=ROOT/'documents/Deystviya_finansovogo_rosta_Dubai_bolshoe_foto.pdf'
pdfmetrics.registerFont(TTFont('Montserrat',str(ROOT/'assets/Montserrat-Regular.ttf')))
pdfmetrics.registerFont(TTFont('Cormorant',str(ROOT/'assets/CormorantGaramond.ttf')))
parts=re.split(r'(?m)^## (\d+)\n',SOURCE.read_text());assert len(parts)==43
entries=[]
for i in range(21):
 n=int(parts[1+i*2]);section=parts[2+i*2];assert n==i+2
 lead=section.strip().splitlines()[0];points=re.findall(r'(?m)^[1-7]\. (.+)$',section)
 focus=re.search(r'(?m)^Главный фокус: (.+)$',section).group(1);assert len(points)==7
 entries.append((n,lead,points,focus))
W,H=A4
im=Image.open(ROOT/'assets/financial-actions-dubai-background.jpeg').convert('RGB')
im=ImageOps.fit(im,(1000,1414),method=Image.Resampling.LANCZOS,centering=(.5,.40))
cover=ImageReader(Image.blend(im,Image.new('RGB',im.size,(28,38,49)),.57))
inner=ImageReader(Image.blend(im,Image.new('RGB',im.size,(250,251,252)),.91))
ink=HexColor('#31495d');muted=HexColor('#647c89');gold=HexColor('#bea87e');white=HexColor('#ffffff')
c=canvas.Canvas(str(OUT),pagesize=A4,pageCompression=1);c.setTitle('Действия для финансового роста — энергии 2–22');c.setAuthor('Lady Adelina')
body=ParagraphStyle('body',fontName='Montserrat',fontSize=11.5,leading=17.5,textColor=ink)
focus_style=ParagraphStyle('focus',fontName='Montserrat',fontSize=11.2,leading=17.5,textColor=ink)
def para(text,x,top,width,style=body):
 p=Paragraph(html.escape(text),style);_,h=p.wrap(width,1000);p.drawOn(c,x,top-h);return top-h

def center(text,y,font,size,color=ink):
 c.setFillColor(color);c.setFont(font,size);c.drawCentredString(W/2,y,text)

def base(label,page):
 c.drawImage(inner,0,0,W,H)
 c.setFillColor(muted);c.setFont('Montserrat',8);c.drawString(52,H-40,'МАТРИЦА СУДЬБЫ  /  ФИНАНСОВЫЙ РОСТ');c.drawRightString(W-52,H-40,label.upper())
 c.setStrokeColor(gold);c.setLineWidth(.5);c.line(52,H-50,W-52,H-50);c.line(52,43,W-52,43)
 c.setFillColor(muted);c.setFont('Montserrat',8);c.drawString(52,27,'Lady Adelina');c.drawRightString(W-52,27,str(page))

c.drawImage(cover,0,0,W,H)
center('МАТРИЦА СУДЬБЫ  /  ДЕНЬГИ И РЕАЛИЗАЦИЯ',H-119,'Montserrat',9,white)
c.setStrokeColor(HexColor('#e1d2b4'));c.setLineWidth(.7);c.line(W/2-107,H-137,W/2+107,H-137)
center('Действия для',H-199,'Cormorant',43,white)
center('финансового роста',H-251,'Cormorant',41,white)
center('ЭНЕРГИИ  2–22',H-290,'Montserrat',10,white)
center('Lady Adelina',56,'Cormorant',18,white)
c.showPage()

base('Как пользоваться',2)
c.bookmarkPage('intro');c.addOutlineEntry('Как пользоваться гайдом','intro',0,False)
c.setFillColor(ink);c.setFont('Cormorant',34);c.drawString(58,H-108,'Твои действия')
c.setFont('Cormorant',27);c.drawString(58,H-145,'для финансового роста')
c.setStrokeColor(gold);c.line(58,H-164,W-58,H-164)
y=H-194
y=para('Найди свою энергию денежного канала в матрице судьбы и открой соответствующую страницу.',58,y,W-116)-20
y=para('Для каждой энергии собраны семь действий и главный фокус, которые помогут выбрать направление развития и практические шаги.',58,y,W-116)-20
y=para('Используй гайд как источник идей: уровень дохода зависит от навыков, спроса, решений и обстоятельств, а не гарантируется номером энергии.',58,y,W-116)
# The selected second photograph belongs only on the introduction page.
assert y>475,y
c.drawImage(str(ROOT/'assets/financial-actions-dubai-portrait-cutout.png'),298,48,width=230,height=432.03,mask='auto')
c.showPage()
for idx,(n,lead,points,focus) in enumerate(entries):
 base(f'{n} энергия',idx+3)
 c.bookmarkPage(f'e{n}');c.addOutlineEntry(f'{n} энергия',f'e{n}',0,False)
 c.setFillColor(muted);c.setFont('Montserrat',9);c.drawString(58,H-94,'ЭНЕРГИЯ ДЕНЕЖНОГО КАНАЛА')
 c.setFillColor(ink);c.setFont('Cormorant',38);c.drawString(58,H-137,str(n))
 y=para(lead,58,H-160,W-116)-23
 c.setFillColor(ink);c.setFont('Cormorant',22);c.drawString(58,y-18,'Что делать');y-=33
 for i,point in enumerate(points,1):
  c.setFillColor(muted);c.setFont('Cormorant',15);c.drawString(58,y-14,f'{i:02d}')
  y=para(point,92,y,W-150)-15
 y-=5;c.setStrokeColor(gold);c.line(58,y,W-58,y);y-=17
 c.setFillColor(ink);c.setFont('Cormorant',20);c.drawString(58,y-16,'Главный фокус');y-=28
 y=para(focus,58,y,W-116,focus_style)
 assert y>55,(n,y)
 c.showPage()
c.save()
print('Created',OUT,'—',len(entries)+2,'pages')
