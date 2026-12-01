import subprocess, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D="/mnt/user-data/project-docs/f5e36cab-c21d-5788-891b-c9bcdff2c6b2/"
NOR=D+"project-file-24155fb8-3275-4abb-87dd-734c30a95e67-Norri_majas.mp4"
DEJ=D+"project-file-e1bd440d-fe19-4daa-8bc3-bd08f628f24d-deja_latino.mp4"
OUT="/home/claude/cepiens/reel_dec"; T=OUT+"/tmp"; os.makedirs(T,exist_ok=True)
PHOTO=sys.argv[1] if len(sys.argv)>1 else None
W,H=1080,1920
SER="/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf"
SERI="/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"
SAN="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
IVORY=(246,241,232); INK=(28,26,24)
def text_png(name, lv, en, band=True, y=1350, italic=False):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    f=ImageFont.truetype(SERI if italic else SER,66); fe=ImageFont.truetype(SAN,30)
    lines=lv.split("\n")
    lh=84; h=len(lines)*lh+60
    if band:
        d.rounded_rectangle((90,y-30,W-90,y+h+10),radius=24,fill=(20,18,16,170))
    cy=y
    for ln in lines:
        w=d.textlength(ln,font=f); d.text(((W-w)/2,cy),ln,font=f,fill=IVORY); cy+=lh
    w=d.textlength(en,font=fe); d.text(((W-w)/2,cy+8),en,font=fe,fill=(215,205,190))
    im.save(f"{T}/{name}.png")
def run(c): subprocess.run(c,check=True)
# blur strip that hides old burned-in subtitles (y 1330-1720)
HIDE="[0:v]split[a][b];[b]crop=1080:400:0:1320,boxblur=40:3,eq=brightness=-0.12[bl];[a][bl]overlay=0:1320[v0]"
def seg(name, src, ss, dur, png, hide=True, zoom=False):
    fc=(HIDE if hide else "[0:v]null[v0]")
    fc+=f";[v0]scale=1080:1920,fps=30,setsar=1"
    if zoom: fc+=f",scale=w='1080*(1+0.03*t/{dur})':h='1920*(1+0.03*t/{dur})':eval=frame,crop=1080:1920"
    fc+="[v1];[v1][1:v]overlay=0:0,format=yuv420p[v]"
    run(["ffmpeg","-v","error","-y","-ss",str(ss),"-t",str(dur),"-i",src,"-loop","1","-t",str(dur),"-i",png,
         "-filter_complex",fc,"-map","[v]","-an","-c:v","libx264","-crf","18","-r","30",f"{T}/{name}.mp4"])
text_png("t1","Decembrī tu esi visiem.","December takes everyone's hours.")
text_png("t2","Kur šajā sarakstā\nesi tu?","Where are you on that list?")
text_png("t3","Viena stunda.\nTikai tev.","One hour. Just yours.")
text_png("t4","1 stunda. 21 diena.","1 hour. 21 days.")
seg("s1",DEJ,1.6,3.2,f"{T}/t1.png")
seg("s2",NOR,0.0,3.0,f"{T}/t2.png")
# s3: photo with coffee (or placeholder)
if PHOTO:
    run(["ffmpeg","-v","error","-y","-loop","1","-t","3.6","-i",PHOTO,"-loop","1","-t","3.6","-i",f"{T}/t3.png","-filter_complex",
      "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,scale=w='1080*(1+0.04*t/3.6)':h='1920*(1+0.04*t/3.6)':eval=frame,crop=1080:1920,fps=30,setsar=1[p];[p][1:v]overlay,format=yuv420p[v]",
      "-map","[v]","-c:v","libx264","-crf","18","-r","30",f"{T}/s3.mp4"])
else:
    im=Image.new("RGB",(W,H),(40,36,32)); d=ImageDraw.Draw(im)
    f=ImageFont.truetype(SAN,40); s="[ZSV foto ar kafijas krūzi]"
    d.text(((W-d.textlength(s,font=f))/2,700),s,font=f,fill=(180,170,155)); im.save(f"{T}/ph.png")
    run(["ffmpeg","-v","error","-y","-loop","1","-t","3.6","-i",f"{T}/ph.png","-loop","1","-t","3.6","-i",f"{T}/t3.png","-filter_complex",
      "[0:v][1:v]overlay,fps=30,format=yuv420p[v]","-map","[v]","-c:v","libx264","-crf","18","-r","30",f"{T}/s3.mp4"])
seg("s4",DEJ,16.4,3.2,f"{T}/t4.png")
# end card
im=Image.new("RGB",(W,H),IVORY); d=ImageDraw.Draw(im)
fl=ImageFont.truetype(SAN,28); f1=ImageFont.truetype(SERI,96); fe=ImageFont.truetype(SAN,34)
def c(s,y,f,col): d.text(((W-d.textlength(s,font=f))/2,y),s,font=f,fill=col)
c("M A N A   S T U N D A",700,fl,(120,110,100)); c("Raksti „stunda”",790,f1,INK); c("Comment “stunda”",940,fe,(110,100,90))
im.save(f"{T}/end.png")
run(["ffmpeg","-v","error","-y","-loop","1","-t","2.8","-i",f"{T}/end.png","-vf","fps=30,format=yuv420p","-c:v","libx264","-crf","18",f"{T}/s5.mp4"])
open(f"{T}/list.txt","w").write("".join(f"file '{T}/s{i}.mp4'\n" for i in range(1,6)))
tot=3.2+3.0+3.6+3.2+2.8
run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{T}/list.txt","-ss","0","-t",str(tot),"-i",DEJ,
     "-filter_complex",f"[1:a]loudnorm=I=-16,afade=t=in:d=0.3,afade=t=out:st={tot-1.2}:d=1.2[a]","-map","0:v","-map","[a]",
     "-c:v","libx264","-crf","19","-pix_fmt","yuv420p","-r","30","-c:a","aac","-b:a","192k","-shortest",
     f"{OUT}/decembri_tu_esi_visiem_{'final' if PHOTO else 'melnraksts'}.mp4"])
print("ok",tot)
