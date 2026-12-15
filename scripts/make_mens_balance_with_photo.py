from pathlib import Path
import pymupdf
R=Path(__file__).resolve().parents[1]
CONTENT=R/'documents/Prorabotka_muzhchiny_balance_intermediate.pdf'
OLD=R/'documents/Prorabotka_energiy_dlya_muzhchiny.pdf'
PHOTO=R/'documents/Prorabotka_energiy_akkuratnye_volosy.pdf'
OUT=R/'documents/Prorabotka_muzhchiny_balans_foto.pdf'
with pymupdf.open(CONTENT) as d,pymupdf.open(PHOTO) as photo:
    toc=d.get_toc();metadata=d.metadata
    d.delete_page(0);d.insert_pdf(photo,from_page=0,to_page=0,start_at=0)
    d.set_toc(toc);d.set_metadata(metadata);d.save(OUT,garbage=4,deflate=True)
with pymupdf.open(OLD) as old,pymupdf.open(PHOTO) as photo,pymupdf.open(OUT) as new:
    assert len(old)==len(new)==16
    assert photo[0].get_text()==new[0].get_text()
    assert photo[0].get_pixmap().samples==new[0].get_pixmap().samples
    for i in range(1,16):
        if i==13: continue
        assert old[i].get_text()==new[i].get_text(),i+1
        assert old[i].get_pixmap().samples==new[i].get_pixmap().samples,i+1
    text=' '.join(new[13].get_text().split())
    assert 'Точка баланса отношений и финансов' in new.get_toc()[12][1]
    assert 'доходы, расходы и финансовые обязательства' in text
    assert 'совместные траты и цели' in text
    for page in (0,13):new[page].get_pixmap(matrix=pymupdf.Matrix(1,1)).save(f'/tmp/male-balance-{page}.png')
print('Обновлены обложка и страница точки баланса; остальные 14 страниц сохранены')
