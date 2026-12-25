from pathlib import Path
import subprocess
import imageio_ffmpeg
import pymupdf as fitz

ROOT=Path(__file__).resolve().parent.parent
old_video=ROOT/'documents/Video_poslanie_2026_zolotoy_shrift.mp4'
voice=ROOT/'assets/leave-2026-intro-voice-guide.mp3'
new_video=ROOT/'documents/Video_poslanie_2026_bez_muzyki.mp4'
old_pdf=ROOT/'documents/Chto_ostavit_v_2026_s_video_zolotoy.pdf'
new_pdf=ROOT/'documents/Chto_ostavit_v_2026_s_video_bez_muzyki.pdf'
# Copy video frames unchanged; the sole audio source is the narration.
subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-hide_banner','-loglevel','error','-y',
 '-i',str(old_video),'-i',str(voice),'-filter_complex','[1:a]adelay=1000|1000,apad,atrim=duration=41[a]',
 '-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','128k','-t','41','-movflags','+faststart',str(new_video)],check=True)
doc=fitz.open(old_pdf); page=doc[1]; annotations=list(page.annots() or [])
assert len(annotations)==1 and annotations[0].type[1]=='FileAttachment'
rect=annotations[0].rect
page.delete_annot(annotations[0])
a=page.add_file_annot(rect.tl,new_video.read_bytes(),filename=new_video.name,ufilename=new_video.name,desc='Видео-послание 2026 без музыки',icon='Paperclip')
a.set_rect(rect);a.set_colors(stroke=(0.75,0.81,0.84));a.update()
doc.save(new_pdf,garbage=4,deflate=True);doc.close()
print('Created',new_video,new_pdf)
