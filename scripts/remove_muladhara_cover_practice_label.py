from pathlib import Path
import pymupdf
R=Path(__file__).resolve().parents[1]
src=R/'documents/Muladhara_Lady_Adelina_pervoe_foto.pdf'
out=R/'documents/Muladhara_Lady_Adelina_bez_nadpisi.pdf'
with pymupdf.open(src) as d:
    toc=d.get_toc()
    rects=d[0].search_for('ПРАКТИЧЕСКОЕ РУКОВОДСТВО')
    assert len(rects)==1
    d[0].add_redact_annot(rects[0],fill=False,cross_out=False)
    d[0].apply_redactions(images=0,graphics=0,text=0)
    assert d.get_toc()==toc
    d.save(out,garbage=4,deflate=True)
with pymupdf.open(src) as old,pymupdf.open(out) as new:
    assert len(old)==len(new)==22 and old.get_toc()==new.get_toc()
    assert 'ПРАКТИЧЕСКОЕ РУКОВОДСТВО' not in new[0].get_text()
    assert old[0].get_text().replace('ПРАКТИЧЕСКОЕ РУКОВОДСТВО\n','')==new[0].get_text()
    for i in range(1,len(old)):
        assert old[i].get_text()==new[i].get_text()
        assert old[i].get_pixmap().samples==new[i].get_pixmap().samples
    new[0].get_pixmap(matrix=pymupdf.Matrix(1,1)).save('/tmp/mul-no-label.png')
print('Удалена надпись; все остальные страницы и закладки сохранены')
