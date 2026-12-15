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
SRC=R/'documents/Prorabotka_energiy_foto.pdf'
TXT=R/'assets/personal-practices-finance-eight.md'
FOCUS=R/'assets/womens-personal-focus.md'
OUT=R/'documents/Prorabotka_dlya_devushki_akcenty_i_citata.pdf'
s=TXT.read_text()
check=s.split('## Твой главный чек-лист проработки\n',1)[1]
check_intro=check.strip().splitlines()[0]
check_items=re.findall(r'(?m)^- (.+)$',check);assert len(check_items)==7
closing=re.search(r'(?m)^Самое важное:.+$',check).group()
focus=FOCUS.read_text();focus_intro=focus.strip().splitlines()[2]
focus_items=re.findall(r'(?m)^[1-7]\. (.+)$',focus);assert len(focus_items)==7
W,H=595.275590551,841.88976378
pdfmetrics.registerFont(TTFont('Montserrat',str(R/'assets/Montserrat-Regular.ttf')))
pdfmetrics.registerFont(TTFont('Cormorant',str(R/'assets/CormorantGaramond.ttf')))
bg=Image.open(R/'assets/personal-practices-background.jpeg').convert('RGB')
bg=ImageOps.fit(bg,(1000,1414),method=Image.Resampling.LANCZOS,centering=(.5,.48))
bg=Image.blend(bg,Image.new('RGB',bg.size,(250,251,251)),.87)
ink=HexColor('#344b5d');muted=HexColor('#657b88');gold=HexColor('#c4ad7a')
style=ParagraphStyle('text',fontName='Montserrat',fontSize=10.1,leading=13.8,textColor=ink)
intro=ParagraphStyle('intro',parent=style,fontSize=9.9,leading=13.8)
b=BytesIO();c=canvas.Canvas(b,pagesize=(W,H),pageCompression=1)
c.drawImage(ImageReader(bg),0,0,W,H)
c.setFillColor(muted);c.setFont('Montserrat',8);c.drawString(52,H-40,'МАТРИЦА СУДЬБЫ  /  ЛИЧНЫЙ ГАЙД');c.drawRightString(W-52,H-40,'РЕКОМЕНДАЦИИ И АКЦЕНТЫ')
c.setStrokeColor(gold);c.setLineWidth(.5);c.line(52,H-50,W-52,H-50);c.line(52,43,W-52,43)
c.setFillColor(muted);c.setFont('Montserrat',8);c.drawString(52,27,'Lady Adelina');c.drawRightString(W-52,27,'15')
def para(text,x,top,width,sty=style):
 p=Paragraph(html.escape(text),sty);_,h=p.wrap(width,1000);p.drawOn(c,x,top-h);return top-h

def heading(text,y):
 c.setFillColor(ink);c.setFont('Cormorant',24);c.drawString(58,y-21,text);return y-30

def points(items,y):
 for k,item in enumerate(items,1):
  c.setFillColor(muted);c.setFont('Cormorant',14);c.drawString(58,y-12,f'{k:02d}')
  y=para(item,88,y,W-146)-4.5
 return y

y=H-68
y=heading('Твой главный чек-лист проработки',y)
y=para(check_intro,58,y,W-116,intro)-8
y=points(check_items,y)-6
y=para(closing,58,y,W-116,intro)-13
c.setStrokeColor(gold);c.line(58,y,W-58,y);y-=12
y=heading('На чём сделать главный акцент',y)
y=para(focus_intro,58,y,W-116,intro)-8
y=points(focus_items,y)-15
c.setStrokeColor(gold);c.line(W/2-65,y,W/2+65,y);y-=23
c.setFillColor(ink);c.setFont('Cormorant',17)
c.drawCentredString(W/2,y,'«Твоя сила — в каждом шаге,')
y-=19
c.drawCentredString(W/2,y,'который ты выбираешь сделать для себя».')
assert y>52,y
c.showPage();c.save();b.seek(0)
with pymupdf.open(SRC) as d,pymupdf.open(stream=b.read(),filetype='pdf') as page:
 toc=d.get_toc();meta=d.metadata
 d.delete_page(14);d.insert_pdf(page)
 toc.append([1,'На чём сделать главный акцент',15])
 d.set_toc(toc);d.set_metadata(meta);d.save(OUT,garbage=4,deflate=True)
with pymupdf.open(SRC) as old,pymupdf.open(OUT) as new:
 assert len(old)==len(new)==15
 for i in range(14):
  assert old[i].get_text()==new[i].get_text(),i
  assert old[i].get_pixmap().samples==new[i].get_pixmap().samples,i
 text=' '.join(new[-1].get_text().split())
 for item in [check_intro,*check_items,closing,focus_intro,*focus_items]:assert item in text,item
 assert 'Твоя сила — в каждом шаге' in text
 assert len(new.get_toc())==15 and new.get_toc()[-1][2]==new.get_toc()[-2][2]==15
 new[-1].get_pixmap(matrix=pymupdf.Matrix(1.3,1.3)).save('/tmp/womens-focus-quote.png')
print('15 страниц, чек-лист и акценты объединены, фото и первые 14 страниц неизменны')
