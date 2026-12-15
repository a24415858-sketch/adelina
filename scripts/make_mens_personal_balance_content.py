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
SOURCE=ROOT/'assets/mens-matrix-practices-personal-balance.md'
OUT=ROOT/'documents/Prorabotka_muzhchiny_personal_intermediate.pdf'
pdfmetrics.registerFont(TTFont('Montserrat',str(ROOT/'assets/Montserrat-Regular.ttf')))
pdfmetrics.registerFont(TTFont('Cormorant',str(ROOT/'assets/CormorantGaramond.ttf')))
text=SOURCE.read_text()
entries=[]
section=''
for chunk in re.split(r'(?m)(?=^## )',text):
    if not chunk.startswith('## '): continue
    header=chunk.splitlines()[0][3:]
    if not re.match(r'^[1-6]\.',header): continue
    section=header
    for sub in re.split(r'(?m)^### ',chunk)[1:]:
        title=sub.splitlines()[0]
        number=re.match(r'(\d+) аркан',title).group(1)
        qualifier='первый' if '(первый)' in title else 'второй' if '(второй)' in title else ''
        points=re.findall(r'(?m)^[1-7]\. (.+)$',sub)
        assert len(points)==7,(section,title)
        entries.append((section,number,qualifier,points))
assert len(entries)==13
check_section=text.split('## 7. Твой главный чек-лист проработки\n',1)[1].split('## 8.',1)[0]
check_intro=check_section.strip().splitlines()[0]
check_points=re.findall(r'(?m)^- (.+)$',check_section);assert len(check_points)==7
focus_section=text.split('## 8. На чём сделать главный акцент\n',1)[1]
focus_intro=focus_section.strip().splitlines()[0]
focus_points=re.findall(r'(?m)^[1-6]\. (.+)$',focus_section);assert len(focus_points)==6

W,H=A4
im=Image.open(ROOT/'assets/personal-practices-background.jpeg').convert('RGB')
im=ImageOps.fit(im,(1000,1414),method=Image.Resampling.LANCZOS,centering=(.5,.48))
cover=ImageReader(Image.blend(im,Image.new('RGB',im.size,(250,251,251)),.22))
inner=ImageReader(Image.blend(im,Image.new('RGB',im.size,(250,251,251)),.87))
ink=HexColor('#344b5d');muted=HexColor('#657b88');gold=HexColor('#c4ad7a')
c=canvas.Canvas(str(OUT),pagesize=A4,pageCompression=1)
c.setTitle('Проработка энергий матрицы судьбы');c.setAuthor('Lady Adelina')
body=ParagraphStyle('body',fontName='Montserrat',fontSize=12.2,leading=19,textColor=ink)
endstyle=ParagraphStyle('end',parent=body,fontSize=11.5,leading=18)
def para(s,x,top,width,sty=body):
    p=Paragraph(html.escape(s),sty);_,h=p.wrap(width,1000);p.drawOn(c,x,top-h);return top-h

def center(txt,y,font,size):
    c.setFillColor(ink);c.setFont(font,size);c.drawCentredString(W/2,y,txt)

def base(title,page):
    c.drawImage(inner,0,0,W,H)
    c.setFillColor(muted);c.setFont('Montserrat',8)
    c.drawString(52,H-40,'МАТРИЦА СУДЬБЫ  /  ЛИЧНЫЙ ГАЙД')
    c.drawRightString(W-52,H-40,title.upper())
    c.setStrokeColor(gold);c.setLineWidth(.5);c.line(52,H-50,W-52,H-50);c.line(52,43,W-52,43)
    c.setFillColor(muted);c.setFont('Montserrat',8);c.drawString(52,27,'Lady Adelina');c.drawRightString(W-52,27,str(page))

c.drawImage(cover,0,0,W,H)
center('МАТРИЦА СУДЬБЫ',H-151,'Montserrat',10)
c.setStrokeColor(gold);c.setLineWidth(.7);c.line(W/2-105,H-170,W/2+105,H-170)
center('Проработка',H-236,'Cormorant',49)
center('твоих энергий',H-288,'Cormorant',43)
center('7 конкретных действий для каждой энергии',H-328,'Montserrat',10)
center('Lady Adelina',62,'Cormorant',17)
c.showPage()

for idx,(section,n,qualifier,points) in enumerate(entries):
    page=idx+2
    base(section,page)
    bookmark=f'e{idx}'
    c.bookmarkPage(bookmark)
    c.addOutlineEntry(f'{section} — {n} энергия'+(f' ({qualifier})' if qualifier else ''),bookmark,0,False)
    c.setFillColor(muted);c.setFont('Montserrat',9);c.drawString(58,H-96,section.upper())
    c.setFillColor(ink);c.setFont('Cormorant',37);c.drawString(58,H-141,f'{n} энергия')
    if qualifier:
        c.setFillColor(muted);c.setFont('Montserrat',9);c.drawString(58,H-164,f'({qualifier})')
    y=H-198
    for k,point in enumerate(points,1):
        c.setFillColor(muted);c.setFont('Cormorant',16);c.drawString(58,y-15,f'{k:02d}')
        y=para(point,92,y,W-150)-26
    assert y>65,(section,n,y)
    c.showPage()

base('Чек-лист',15)
c.bookmarkPage('check');c.addOutlineEntry('Твой главный чек-лист проработки','check',0,False)
c.setFillColor(ink);c.setFont('Cormorant',30);c.drawString(58,H-104,'Твой главный чек-лист')
c.setFont('Cormorant',26);c.drawString(58,H-138,'проработки')
y=para(check_intro,58,H-165,W-116,endstyle)-27
for k,point in enumerate(check_points,1):
    c.setFillColor(muted);c.setFont('Cormorant',16);c.drawString(58,y-15,f'{k:02d}')
    y=para(point,92,y,W-150,endstyle)-18
assert y>60
c.showPage()

base('Главные акценты',16)
c.bookmarkPage('focus');c.addOutlineEntry('На чём сделать главный акцент','focus',0,False)
c.setFillColor(ink);c.setFont('Cormorant',30);c.drawString(58,H-104,'На чём сделать')
c.setFont('Cormorant',28);c.drawString(58,H-138,'главный акцент')
y=para(focus_intro,58,H-165,W-116,endstyle)-27
for k,point in enumerate(focus_points,1):
    c.setFillColor(muted);c.setFont('Cormorant',16);c.drawString(58,y-15,f'{k:02d}')
    y=para(point,92,y,W-150,endstyle)-21
assert y>60
c.showPage();c.save()
print('Created',OUT,'—',len(entries)+3,'pages')
