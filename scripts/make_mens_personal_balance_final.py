from pathlib import Path
import re
import pymupdf
R=Path(__file__).resolve().parents[1]
CONTENT=R/'documents/Prorabotka_muzhchiny_personal_intermediate.pdf'
OLD=R/'documents/Prorabotka_muzhchiny_balans_foto.pdf'
OUT=R/'documents/Prorabotka_muzhchiny_lichny_balans.pdf'
SOURCE=R/'assets/mens-matrix-practices-personal-balance.md'
with pymupdf.open(CONTENT) as d,pymupdf.open(OLD) as old:
    toc=d.get_toc();metadata=d.metadata
    d.delete_page(0);d.insert_pdf(old,from_page=0,to_page=0,start_at=0)
    d.set_toc(toc);d.set_metadata(metadata);d.save(OUT,garbage=4,deflate=True)
with pymupdf.open(OLD) as old,pymupdf.open(OUT) as new:
    assert len(old)==len(new)==16 and old.get_toc()==new.get_toc()
    for i in range(16):
        if i==13: continue
        assert old[i].get_text()==new[i].get_text(),i+1
        assert old[i].get_pixmap().samples==new[i].get_pixmap().samples,i+1
    s=SOURCE.read_text().split('## 6. Точка баланса отношений и финансов',1)[1].split('## 7.',1)[0]
    points=re.findall(r'(?m)^[1-7]\. (.+)$',s);assert len(points)==7
    txt=' '.join(new[13].get_text().split());pos=0
    for point in points:
        pos=txt.find(point,pos);assert pos>=0,point
        pos+=len(point)
    assert 'совместн' not in txt.lower()
    new[13].get_pixmap(matrix=pymupdf.Matrix(1,1)).save('/tmp/male-personal-balance.png')
print('Обновлена только страница точки баланса; фото и остальные страницы без изменений')
