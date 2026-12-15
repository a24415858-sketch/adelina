from pathlib import Path
from io import BytesIO
import html
from PIL import Image,ImageOps
import pymupdf
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph

R=Path(__file__).resolve().parents[1]
SRC=R/'documents/Prorabotka_dlya_devushki_akcenty_i_citata.pdf'
OUT=R/'documents/Prorabotka_dlya_devushki_tochka_balansa.pdf'
points=[
'Не пытайся контролировать каждый шаг партнёра и не торопи развитие отношений.',
'Не соревнуйся с партнёром за лидерство: учись договариваться и действовать командой.',
'Сохраняй собственные интересы, цели и увлечения в отношениях.',
'Веди учёт личных доходов и расходов и планируй свой бюджет.',
'Регулярно откладывай посильную часть дохода, создавая финансовую подушку.',
'Ставь финансовые цели и двигайся к ним последовательно, не принимая решений на эмоциях.',
'Уделяй внимание и личной жизни, и финансовой самостоятельности, не ставя одно полностью выше другого.',
]
assert len(points)==7
W,H=595.275590551,841.88976378
pdfmetrics.registerFont(TTFont('Montserrat',str(R/'assets/Montserrat-Regular.ttf')))
pdfmetrics.registerFont(TTFont('Cormorant',str(R/'assets/CormorantGaramond.ttf')))
im=Image.open(R/'assets/personal-practices-background.jpeg').convert('RGB')
im=ImageOps.fit(im,(1000,1414),method=Image.Resampling.LANCZOS,centering=(.5,.48))
im=Image.blend(im,Image.new('RGB',im.size,(250,251,251)),.87)
ink=HexColor('#344b5d');muted=HexColor('#657b88');gold=HexColor('#c4ad7a')
style=ParagraphStyle('body',fontName='Montserrat',fontSize=12.2,leading=19,textColor=ink)
b=BytesIO();c=canvas.Canvas(b,pagesize=(W,H),pageCompression=1)
c.drawImage(ImageReader(im),0,0,W,H)
heading='6. ТОЧКА БАЛАНСА ОТНОШЕНИЙ И ФИНАНСОВ'
c.setFillColor(muted);c.setFont('Montserrat',8);c.drawString(52,H-40,'МАТРИЦА СУДЬБЫ  /  ЛИЧНЫЙ ГАЙД');c.drawRightString(W-52,H-40,heading)
c.setStrokeColor(gold);c.setLineWidth(.5);c.line(52,H-50,W-52,H-50);c.line(52,43,W-52,43)
c.setFillColor(muted);c.setFont('Montserrat',8);c.drawString(52,27,'Lady Adelina');c.drawRightString(W-52,27,'14')
c.setFont('Montserrat',9);c.drawString(58,H-96,heading)
c.setFillColor(ink);c.setFont('Cormorant',37);c.drawString(58,H-141,'7 энергия')
y=H-198
for i,point in enumerate(points,1):
 c.setFillColor(muted);c.setFont('Cormorant',16);c.drawString(58,y-15,f'{i:02d}')
 p=Paragraph(html.escape(point),style);_,h=p.wrap(W-150,1000);p.drawOn(c,92,y-h);y-=h+26
assert y>65,y
c.showPage();c.save();b.seek(0)
with pymupdf.open(SRC) as doc,pymupdf.open(stream=b.read(),filetype='pdf') as page:
 toc=doc.get_toc();meta=doc.metadata
 doc.delete_page(13);doc.insert_pdf(page,start_at=13)
 entry=[x for x in toc if x[2]==14];assert len(entry)==1
 entry[0][1]='6. Точка баланса отношений и финансов — 7 энергия'
 doc.set_toc(toc);doc.set_metadata(meta);doc.save(OUT,garbage=4,deflate=True)
with pymupdf.open(SRC) as old,pymupdf.open(OUT) as new:
 assert len(new)==len(old)==15
 for i in range(15):
  if i==13:continue
  assert old[i].get_text()==new[i].get_text(),i
  assert old[i].get_pixmap().samples==new[i].get_pixmap().samples,i
 text=' '.join(new[13].get_text().split());pos=0
 for item in points:
  ix=text.find(item,pos);assert ix>=0,item;pos=ix+len(item)
 assert len(new.get_toc())==15
 new[13].get_pixmap(matrix=pymupdf.Matrix(1,1)).save('/tmp/womens-balanced.png')
print('Точка баланса обновлена, все прочие страницы и фото сохранены')
