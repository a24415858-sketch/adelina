from pathlib import Path
from io import BytesIO
import re,html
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
SRC=R/'documents/Prorabotka_muzhchiny_7_akcentov.pdf'
TXT=R/'assets/mens-matrix-practices-seven-focus.md'
OUT=R/'documents/Prorabotka_muzhchiny_s_citatoy.pdf'
s=TXT.read_text()
check=s.split('## 7. Твой главный чек-лист проработки\n',1)[1].split('## 8.',1)[0]
check_intro=check.strip().splitlines()[0]
check_items=re.findall(r'(?m)^- (.+)$',check);assert len(check_items)==7
focus=s.split('## 8. На чём сделать главный акцент\n',1)[1]
focus_intro=focus.strip().splitlines()[0]
focus_items=re.findall(r'(?m)^[1-7]\. (.+)$',focus);assert len(focus_items)==7
W,H=595.275590551,841.88976378
pdfmetrics.registerFont(TTFont('Montserrat',str(R/'assets/Montserrat-Regular.ttf')))
pdfmetrics.registerFont(TTFont('Cormorant',str(R/'assets/CormorantGaramond.ttf')))
bg=Image.open(R/'assets/personal-practices-background.jpeg').convert('RGB')
bg=ImageOps.fit(bg,(1000,1414),method=Image.Resampling.LANCZOS,centering=(.5,.48))
bg=Image.blend(bg,Image.new('RGB',bg.size,(250,251,251)),.87)
ink=HexColor('#344b5d');muted=HexColor('#657b88');gold=HexColor('#c4ad7a')
style=ParagraphStyle('text',fontName='Montserrat',fontSize=10.4,leading=14.4,textColor=ink)
intro=ParagraphStyle('intro',parent=style,fontSize=10.1,leading=14.0)
b=BytesIO();c=canvas.Canvas(b,pagesize=(W,H),pageCompression=1)
c.drawImage(ImageReader(bg),0,0,W,H)
c.setFillColor(muted);c.setFont('Montserrat',8);c.drawString(52,H-40,'МАТРИЦА СУДЬБЫ  /  ЛИЧНЫЙ ГАЙД');c.drawRightString(W-52,H-40,'РЕКОМЕНДАЦИИ И АКЦЕНТЫ')
c.setStrokeColor(gold);c.setLineWidth(.5);c.line(52,H-50,W-52,H-50);c.line(52,43,W-52,43)
c.setFillColor(muted);c.setFont('Montserrat',8);c.drawString(52,27,'Lady Adelina');c.drawRightString(W-52,27,'15')
def para(text,x,top,width,sty=style):
 p=Paragraph(html.escape(text),sty);_,h=p.wrap(width,1000);p.drawOn(c,x,top-h);return top-h

def heading(text,y):
 c.setFillColor(ink);c.setFont('Cormorant',25);c.drawString(58,y-22,text);return y-31

def points(items,y):
 for k,item in enumerate(items,1):
  c.setFillColor(muted);c.setFont('Cormorant',14);c.drawString(58,y-12,f'{k:02d}')
  y=para(item,88,y,W-146)-6
 return y

y=H-70
y=heading('Твой главный чек-лист проработки',y)
y=para(check_intro,58,y,W-116,intro)-12
y=points(check_items,y)-13
c.setStrokeColor(gold);c.line(58,y,W-58,y);y-=15
y=heading('На чём сделать главный акцент',y)
y=para(focus_intro,58,y,W-116,intro)-12
y=points(focus_items,y)
y-=28
c.setStrokeColor(gold);c.line(W/2-68,y,W/2+68,y)
y-=29
c.setFillColor(ink);c.setFont('Cormorant',19)
c.drawCentredString(W/2,y,'«Каждый шаг, сделанный сегодня, —')
y-=22
c.drawCentredString(W/2,y,'твоя опора и уверенность завтра».')
assert y>58,y
c.showPage();c.save();b.seek(0)
with pymupdf.open(SRC) as d,pymupdf.open(stream=b.read(),filetype='pdf') as page:
 toc=d.get_toc();meta=d.metadata
 d.delete_page(14);d.insert_pdf(page)
 for entry in toc:
  if entry[2]==16:entry[2]=15
 d.set_toc(toc);d.set_metadata(meta);d.save(OUT,garbage=4,deflate=True)
with pymupdf.open(SRC) as old,pymupdf.open(OUT) as new:
 assert len(old)==15 and len(new)==15
 for i in range(14):
  assert old[i].get_text()==new[i].get_text(),i
  assert old[i].get_pixmap().samples==new[i].get_pixmap().samples,i
 text=' '.join(new[-1].get_text().split())
 for item in [check_intro,*check_items,focus_intro,*focus_items]:assert item in text,item
 assert len(new.get_toc())==15 and new.get_toc()[-1][2]==new.get_toc()[-2][2]==15
 new[-1].get_pixmap(matrix=pymupdf.Matrix(1.3,1.3)).save('/tmp/mens-quote-page.png')
print('15 страниц, рекомендации и акценты объединены, первые 14 страниц не изменены')
