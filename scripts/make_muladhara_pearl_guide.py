from pathlib import Path
import html
import pymupdf
from PIL import Image, ImageOps
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph

ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/'assets/muladhara-notes-source.pdf'
OUT=ROOT/'documents/Muladhara_zhemchug_gayd.pdf'
pdfmetrics.registerFont(TTFont('Montserrat',str(ROOT/'assets/Montserrat-Regular.ttf')))
pdfmetrics.registerFont(TTFont('Cormorant',str(ROOT/'assets/CormorantGaramond.ttf')))
src=pymupdf.open(SOURCE)
assert len(src)==22
entries=[]
for n in range(2,23):
    page=src[n-1]
    header=page.get_text('blocks')[0][4]
    assert f'{n:02d}' in header, (n,header)
    blocks=page.get_text('blocks')[1:-1]
    assert len(blocks)==7,(n,len(blocks))
    entries.append((n,[' '.join(b[4].split()) for b in blocks]))

W,H=A4
# Crop to A4 proportion without distorting the supplied image.
im=Image.open(ROOT/'assets/muladhara-pearl-background.jpeg').convert('RGB')
im=ImageOps.fit(im,(1000,1414),method=Image.Resampling.LANCZOS,centering=(.5,.44))
cover=ImageReader(Image.blend(im,Image.new('RGB',im.size,(250,251,251)),.30))
interior=ImageReader(Image.blend(im,Image.new('RGB',im.size,(250,251,251)),.86))
ink=HexColor('#344b5d'); muted=HexColor('#617783'); gold=HexColor('#c4ad7a')
c=canvas.Canvas(str(OUT),pagesize=A4,pageCompression=1)
c.setTitle('Муладхара — практическое руководство')
c.setAuthor('Заметки Хель')
style=ParagraphStyle('practice',fontName='Montserrat',fontSize=12.4,leading=19,textColor=ink)
def para(text,x,top,w):
    p=Paragraph(html.escape(text),style); _,height=p.wrap(w,1000); p.drawOn(c,x,top-height);return top-height

def center(txt,y,font,size):
    c.setFillColor(ink); c.setFont(font,size); c.drawCentredString(W/2,y,txt)

c.drawImage(cover,0,0,width=W,height=H)
center('ПРАКТИЧЕСКОЕ РУКОВОДСТВО',H-172,'Montserrat',10)
c.setStrokeColor(gold); c.setLineWidth(.7); c.line(W/2-130,H-190,W/2+130,H-190)
center('Муладхара',H-262,'Cormorant',52)
center('гармонизация корневой чакры',H-300,'Cormorant',25)
center('Твоя внутренняя опора.',H-348,'Montserrat',10.5)
center('Твоё тело. Твоя безопасность.',H-368,'Montserrat',10.5)
center('ПО МАТЕРИАЛАМ «ЗАМЕТКИ ХЕЛЬ»',62,'Montserrat',8)
c.showPage()

for n,points in entries:
    c.drawImage(interior,0,0,width=W,height=H)
    c.setFillColor(muted); c.setFont('Montserrat',8)
    c.drawString(52,H-40,'МУЛАДХАРА  /  КОРНЕВАЯ ЧАКРА')
    c.drawRightString(W-52,H-40,f'{n} ЭНЕРГИЯ')
    c.setStrokeColor(gold); c.setLineWidth(.5); c.line(52,H-50,W-52,H-50)
    c.bookmarkPage(f'e{n}'); c.addOutlineEntry(f'Энергия {n}',f'e{n}',0,False)
    c.setFillColor(muted); c.setFont('Montserrat',9); c.drawString(58,H-96,'ЭНЕРГИЯ')
    c.setFillColor(ink); c.setFont('Cormorant',40); c.drawString(58,H-140,str(n))
    c.setFont('Cormorant',23); c.drawString(58,H-182,'Практики для внутренней опоры')
    y=H-212
    for j,point in enumerate(points,1):
        c.setFillColor(muted); c.setFont('Cormorant',16); c.drawString(58,y-15,f'{j:02d}')
        bottom=para(point,92,y,W-150)
        y=bottom-24
    assert y>65,(n,y)
    c.setStrokeColor(gold); c.line(52,43,W-52,43)
    c.setFillColor(muted); c.setFont('Montserrat',8); c.drawString(52,27,'ПО МАТЕРИАЛАМ «ЗАМЕТКИ ХЕЛЬ»')
    c.drawRightString(W-52,27,str(n))
    c.showPage()
c.save()
print(f'{OUT}: {len(entries)+1} pages, {len(entries)*7} practices')
