from pathlib import Path
from io import BytesIO
from PIL import Image,ImageOps
import pymupdf
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
R=Path(__file__).resolve().parents[1]
SRC=R/'documents/Muladhara_Lady_Adelina_foto.pdf'
OUT=R/'documents/Muladhara_Lady_Adelina_pervoe_foto.pdf'
W,H=595.275590551,841.88976378
pdfmetrics.registerFont(TTFont('Montserrat',str(R/'assets/Montserrat-Regular.ttf')))
pdfmetrics.registerFont(TTFont('Cormorant',str(R/'assets/CormorantGaramond.ttf')))
im=Image.open(R/'assets/muladhara-pearl-background.jpeg').convert('RGB')
im=ImageOps.fit(im,(1000,1414),method=Image.Resampling.LANCZOS,centering=(.5,.44))
im=Image.blend(im,Image.new('RGB',im.size,(250,251,251)),.30)
b=BytesIO();c=canvas.Canvas(b,pagesize=(W,H),pageCompression=1)
c.drawImage(ImageReader(im),0,0,W,H)
c.drawImage(str(R/'assets/muladhara-photo-9467-first-transparent.png'),225,80,width=360,height=358.6,mask='auto')
ink=HexColor('#344b5d');gold=HexColor('#c4ad7a')
def center(txt,y,font,size):
 c.setFillColor(ink);c.setFont(font,size);c.drawCentredString(W/2,y,txt)
center('ПРАКТИЧЕСКОЕ РУКОВОДСТВО',H-130,'Montserrat',10)
c.setStrokeColor(gold);c.setLineWidth(.7);c.line(W/2-130,H-148,W/2+130,H-148)
center('Муладхара',H-215,'Cormorant',52)
center('гармонизация корневой чакры',H-253,'Cormorant',25)
center('Твоя внутренняя опора.',H-297,'Montserrat',10.5)
center('Твоё тело. Твоя безопасность.',H-317,'Montserrat',10.5)
center('Lady Adelina',54,'Cormorant',17)
c.showPage();c.save();b.seek(0)
with pymupdf.open(SRC) as d,pymupdf.open(stream=b.read(),filetype='pdf') as cover:
 toc=d.get_toc();meta=d.metadata
 d.delete_page(0);d.insert_pdf(cover,start_at=0);d.set_toc(toc);d.set_metadata(meta)
 d.save(OUT,garbage=4,deflate=True)
with pymupdf.open(SRC) as a,pymupdf.open(OUT) as d:
 assert len(a)==len(d)==22 and a.get_toc()==d.get_toc()
 for i in range(1,len(a)):
  assert a[i].get_text()==d[i].get_text(),i
  assert a[i].get_pixmap().samples==d[i].get_pixmap().samples,i
 d[0].get_pixmap(matrix=pymupdf.Matrix(1.5,1.5)).save('/tmp/mul-first-photo-cover.png')
print('Saved:',OUT,'— 22 страницы, 21 внутренняя страница без изменений')
