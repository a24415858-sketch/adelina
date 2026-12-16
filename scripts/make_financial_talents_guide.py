from pathlib import Path
import html,json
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
OUT=ROOT/'documents/Talanty_denezhnogo_kanala_Lady_Adelina.pdf'
data=json.loads((ROOT/'assets/financial-talents-3-22.json').read_text())
assert [e['number'] for e in data]==list(range(3,23))
pdfmetrics.registerFont(TTFont('Montserrat',str(ROOT/'assets/Montserrat-Regular.ttf')))
pdfmetrics.registerFont(TTFont('Cormorant',str(ROOT/'assets/CormorantGaramond.ttf')))
W,H=A4
im=Image.open(ROOT/'assets/financial-talents-yacht.jpeg').convert('RGB')
im=ImageOps.fit(im,(1000,1414),method=Image.Resampling.LANCZOS,centering=(.5,.06))
cover=ImageReader(Image.blend(im,Image.new('RGB',im.size,(26,40,61)),.34))
interior=ImageReader(Image.blend(im,Image.new('RGB',im.size,(250,251,252)),.91))
ink=HexColor('#2f455b');muted=HexColor('#607789');gold=HexColor('#c2ad83');white=HexColor('#fffefd')
c=canvas.Canvas(str(OUT),pagesize=A4,pageCompression=1)
c.setTitle('Таланты денежного канала');c.setAuthor('Lady Adelina')
body=ParagraphStyle('body',fontName='Montserrat',fontSize=12.1,leading=19.3,textColor=ink,allowWidows=0,allowOrphans=0)
intro=ParagraphStyle('intro',parent=body,fontSize=12,leading=19)
def para(text,x,top,width,style=body):
 p=Paragraph(html.escape(text),style);_,h=p.wrap(width,1000);p.drawOn(c,x,top-h);return top-h

def center(text,y,font,size,color=ink):
 c.setFillColor(color);c.setFont(font,size);c.drawCentredString(W/2,y,text)

def base(label,page):
 c.drawImage(interior,0,0,W,H)
 c.setFillColor(muted);c.setFont('Montserrat',8);c.drawString(52,H-40,'МАТРИЦА СУДЬБЫ  /  ДЕНЕЖНЫЙ КАНАЛ');c.drawRightString(W-52,H-40,label.upper())
 c.setStrokeColor(gold);c.setLineWidth(.5);c.line(52,H-50,W-52,H-50);c.line(52,43,W-52,43)
 c.setFillColor(muted);c.setFont('Montserrat',8);c.drawString(52,27,'Lady Adelina');c.drawRightString(W-52,27,str(page))

def block(name,text,y):
 c.setFillColor(ink);c.setFont('Cormorant',22);c.drawString(58,y-19,name)
 return para(text,58,y-31,W-116)-25

c.drawImage(cover,0,0,W,H)
center('МАТРИЦА СУДЬБЫ  /  ДЕНЕЖНЫЙ КАНАЛ',H-88,'Montserrat',9,white)
c.setStrokeColor(HexColor('#e3d4b6'));c.setLineWidth(.7);c.line(W/2-105,H-105,W/2+105,H-105)
center('Твой талант',H-164,'Cormorant',48,white)
center('и деньги',H-213,'Cormorant',44,white)
center('ЭНЕРГИИ  3–22',H-248,'Montserrat',10,white)
center('Lady Adelina',52,'Cormorant',18,white)
c.showPage()

base('Как пользоваться',2)
c.bookmarkPage('intro');c.addOutlineEntry('Как пользоваться гайдом','intro',0,False)
c.setFillColor(ink);c.setFont('Cormorant',34);c.drawString(58,H-104,'Твой талант')
c.setFont('Cormorant',27);c.drawString(58,H-140,'может приносить доход')
c.setStrokeColor(gold);c.line(58,H-160,W-58,H-160)
y=H-189
y=para('Какая твоя способность кажется тебе чем-то привычным, хотя другие могли бы увидеть в ней ценность?',58,y,W-116,intro)-20
y=para('Посмотри число под знаком $ в финансовом канале своей матрицы и найди соответствующую энергию в этом гайде.',58,y,W-116,intro)-20
y=para('В каждом описании ты найдёшь возможную сильную сторону, идеи для реализации и первый шаг, который поможет исследовать свой навык.',58,y,W-116,intro)-22
y=para('Эти описания — идеи для самопознания, а не гарантия заработка. Выбирай направление с учётом интересов, опыта и необходимой профессиональной подготовки.',58,y,W-116,intro)
assert y>60
c.showPage()

for idx,e in enumerate(data):
 n=e['number'];base(f'{n} ЭНЕРГИЯ',idx+3)
 c.bookmarkPage(f'energy{n}');c.addOutlineEntry(f'{n} энергия',f'energy{n}',0,False)
 c.setFillColor(muted);c.setFont('Montserrat',9);c.drawString(58,H-96,'ЭНЕРГИЯ ДЕНЕЖНОГО КАНАЛА')
 c.setFillColor(ink);c.setFont('Cormorant',40);c.drawString(58,H-141,str(n))
 y=H-168
 y=block('Твоя сильная сторона',e['potential'],y)
 y=block('Где это применить',e['directions'],y)
 y=block('С чего начать',e['step'],y)
 assert y>56,(n,y)
 c.showPage()
c.save()
print('Created',OUT,'—',len(data)+2,'pages')
