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
SRC=R/'documents/Prorabotka_energiy_foto.pdf'
OUT=R/'documents/Prorabotka_energiy_akkuratnye_volosy.pdf'
W,H=595.275590551,841.88976378
pdfmetrics.registerFont(TTFont('Montserrat',str(R/'assets/Montserrat-Regular.ttf')))
pdfmetrics.registerFont(TTFont('Cormorant',str(R/'assets/CormorantGaramond.ttf')))
im=Image.open(R/'assets/personal-practices-background.jpeg').convert('RGB')
im=ImageOps.fit(im,(1000,1414),method=Image.Resampling.LANCZOS,centering=(.5,.48))
im=Image.blend(im,Image.new('RGB',im.size,(250,251,251)),.22)
b=BytesIO();c=canvas.Canvas(b,pagesize=(W,H),pageCompression=1)
c.drawImage(ImageReader(im),0,0,W,H)
c.drawImage(str(R/'assets/energies-meditation-photo-hair-refined.png'),246,83,width=317,height=432,mask='auto')
ink=HexColor('#344b5d');gold=HexColor('#c4ad7a')
def center(txt,y,font,size):
 c.setFillColor(ink);c.setFont(font,size);c.drawCentredString(W/2,y,txt)
center('МАТРИЦА СУДЬБЫ',H-151,'Montserrat',10)
c.setStrokeColor(gold);c.setLineWidth(.7);c.line(W/2-105,H-170,W/2+105,H-170)
center('Проработка',H-236,'Cormorant',49)
center('твоих энергий',H-288,'Cormorant',43)
center('7 конкретных действий для каждой энергии',H-328,'Montserrat',10)
center('Lady Adelina',62,'Cormorant',17)
c.showPage();c.save();b.seek(0)
with pymupdf.open(SRC) as d,pymupdf.open(stream=b.read(),filetype='pdf') as cover:
 toc=d.get_toc();meta=d.metadata;d.delete_page(0);d.insert_pdf(cover,start_at=0);d.set_toc(toc);d.set_metadata(meta);d.save(OUT,garbage=4,deflate=True)
with pymupdf.open(SRC) as old,pymupdf.open(OUT) as new:
 assert len(old)==len(new)==15 and old.get_toc()==new.get_toc()
 assert old[0].get_text()==new[0].get_text()
 for i in range(1,len(old)):
  assert old[i].get_text()==new[i].get_text(),i
  assert old[i].get_pixmap().samples==new[i].get_pixmap().samples,i
 new[0].get_pixmap(matrix=pymupdf.Matrix(1.5,1.5)).save('/tmp/personal-refined-cover.png')
print('Saved',OUT,'— 15 pages, 14 interior pages unchanged')
