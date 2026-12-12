# Intro: bonul și ștampila

`intro_bon_stampila.mp4`: 4,5 s, 1080p, 24 fps, cu sunet real (vezi `sunet/CREDITE.md`).

Refacere:
```
blender --background --python video/blender/bon_stampila.py -- --tot
ffmpeg -framerate 24 -i video/blender/out/cadru_%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 video/blender/out/bon_stampila.mp4
ffmpeg -i video/blender/out/bon_stampila.mp4 -i video/blender/sunet/Atm_printer_prints_statement_of_account.ogg -i video/blender/sunet/Rubber_seal_dabbed_on_ink_pad.ogg \
  -filter_complex "[1:a]atrim=48.44:50.1,asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=1.45:d=0.2,volume=0.8[p];[2:a]atrim=11.38:11.95,asetpts=PTS-STARTPTS,afade=t=out:st=0.4:d=0.15,volume=1.6,adelay=1897|1897[s];[p][s]amix=inputs=2:duration=longest:normalize=0,apad=whole_dur=4.5[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 160k -shortest video/blender/intro_bon_stampila.mp4
```
