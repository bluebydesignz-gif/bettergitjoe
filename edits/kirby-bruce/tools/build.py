"""Kirby: "Bruce's damage assessment" reel (9:16, 30 fps, about 16 s).

usage: python3 tools/build.py <media_dir> <work_dir> <out.mp4>
media_dir holds IMG_0291.MOV (Bruce video) and the jpg conversions of the car photos.
Real footage only. The video's music is dropped (copyrighted); add a trending sound in Instagram.
The GEICO photo is left out on purpose (brand rule: never name or mock an insurer).
"""
import os, sys, subprocess, json
M, WK, OUT = sys.argv[1:4]
os.makedirs(WK, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = "/home/user/bettergitjoe/edits/certified-wild-total-loss/hf/assets"
W, H, FPS = 1080, 1920, 30
VID = f"{M}/IMG_0291.MOV"

def run(c): subprocess.run(c, check=True)
COMMON = ["-an", "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-pix_fmt", "yuv420p", "-r", str(FPS)]
GRADE = "eq=contrast=1.04:saturation=1.06"

def vclip(name, t0, dur):
    # phone video is portrait after rotation; fill 1080x1920
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", str(dur), "-i", VID, "-vf",
         f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{GRADE},setsar=1",
         *COMMON, f"{WK}/{name}.mp4"])

def sclip(name, t, dur, z1=1.12):
    # hold one sharp frame of the phone video with a slow push-in (the door footage after it is out of focus)
    still = f"{WK}/{name}_still.png"
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", VID, "-frames:v", "1",
         "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}", still])
    n = int(dur * FPS)
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(dur), "-i", still, "-vf",
         f"scale=2160:3840,zoompan=z='1+({z1}-1)*on/{n}':x='(iw-iw/zoom)*0.6':y='(ih-ih/zoom)*0.3':d={n}:s={W}x{H}:fps={FPS},"
         f"{GRADE},setsar=1,trim=duration={dur}", *COMMON, f"{WK}/{name}.mp4"])

def aiclip(name, path, t0, dur):
    # AI-animated goodbye (Veo 3.1 Lite from a real still of Bruce): vertical picture sits pillarboxed in a 1280x720 frame
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", str(dur), "-i", path, "-vf",
         f"crop=400:712:440:4,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6,fps={FPS},{GRADE},setsar=1",
         *COMMON, f"{WK}/{name}.mp4"])

def pclip(name, img, dur, z0=1.0, z1=1.08, fx=0.5, fy=0.5):
    # landscape photo: blurred fill behind, the photo large in the middle with a slow push-in
    n = int(dur * FPS)
    fg = (f"[0]scale=1500:-2,zoompan=z='{z0}+({z1}-{z0})*on/{n}':x='(iw-iw/zoom)*{fx}':y='(ih-ih/zoom)*{fy}'"
          f":d={n}:s=1500x1125:fps={FPS},scale=1060:-2[fg]")
    bg = f"[0]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=40,eq=brightness=-0.12[bg]"
    run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(dur), "-i", img, "-filter_complex",
         f"{bg};{fg};[bg][fg]overlay=(W-w)/2:(H-h)/2-40,{GRADE},setsar=1,trim=duration={dur}",
         *COMMON, f"{WK}/{name}.mp4"])

# (id, kind, args, duration)
SHOTS = [
    # timed to the narration (vo.mp3, David - British Documentary, ElevenLabs v4)
    ("a", "v", (0.3,), 3.2),                      # Bruce, face on      | "Here, in the wilds of Kirby, we find Bruce,
    ("b", "v", (4.6,), 2.6),                      # collar tag           |  head of damage inspection."
    ("c1", "p", ("IMG_0163.jpg", 1.0, 1.10, 0.5, 0.4), 1.05),   #         | "A customer approaches with a simple question.
    ("c2", "p", ("IMG_0168.jpg", 1.0, 1.10, 0.5, 0.5), 1.05),
    ("c3", "p", ("IMG_0169.jpg", 1.05, 1.18, 0.4, 0.5), 1.05),
    ("c4", "p", ("IMG_0170.jpg", 1.0, 1.10, 0.3, 0.5), 1.05),
    ("c5", "p", ("IMG_0171.jpg", 1.0, 1.12, 0.6, 0.5), 1.05),   #         |  Can you fix it?"
    ("d", "v", (12.3,), 4.0),                     # the patch           | "Bruce considers the evidence... professional opinion."
    ("e", "p", ("IMG_0181.jpg", 1.0, 1.08, 0.5, 0.6), 2.2),    # towed   | "Total loss."
    ("f", "ai", ("bruce_goodbye_ai.mp4", 3.2), 4.7),   # Bruce waves a paw, then barks (AI-animated from his real photo)
]
AI_T0 = 3.2; BARK_AT_AI = 6.68                    # his mouth opens at 6.68 s of the AI clip
segs = []
for sid, kind, a, d in SHOTS:
    if kind == "v": vclip(sid, a[0], d)
    elif kind == "s": sclip(sid, a[0], d)
    elif kind == "ai": aiclip(sid, f"{M}/{a[0]}", a[1], d)
    else: pclip(sid, f"{M}/{a[0]}", d, *a[1:])
    segs.append(f"{WK}/{sid}.mp4")
starts, t = {}, 0.0
for (sid, _, _, d) in SHOTS: starts[sid] = round(t, 3); t += d
END_START, END_DUR = t, 6.3
DUR = round(t + END_DUR, 3)
with open(f"{WK}/list.txt", "w") as f:
    for s in segs: f.write(f"file '{s}'\n")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{WK}/list.txt",
     "-vf", f"tpad=stop_mode=clone:stop_duration={END_DUR}", *COMMON, f"{WK}/base.mp4"])

# text cards as transparent PNGs (Barlow, brand reds), shown with fades
CARDS = [  # id, html, start, end, top
    ("t1", '<div class="k">MEET</div><div class="h">BRUCE</div><div class="s">Head of damage inspection<br/>Certified Collision · Kirby</div>', 0.25, starts["b"] + 1.1, 260),
    ("t2", '<div class="q">“Can you<br/>fix it?”</div>', starts["c1"] + 0.1, starts["d"] - 0.05, 230),
    ("t3", '<div class="s2">Bruce’s professional opinion:</div>', starts["d"] + 0.1, starts["e"] - 0.05, 230),
    ("t4", '<div class="h red">TOTAL LOSS</div>', starts["e"] + 0.15, starts["f"] - 0.05, 300),
]

# spoken captions, synced to the narration (word times from vo.mp3); *word* = highlighted
VO_SPLIT, VO_A_AT = 19.0, 0.3                       # narration up to "farewell" plays from 0.3 s
VO_B_FROM, VO_B_AT = 19.05, END_START + 0.25         # the closer plays on the end card
def vt(s): return s + VO_A_AT if s < VO_SPLIT else s - VO_B_FROM + VO_B_AT
CAPS = [  # (text, vo start, vo end)
    ("Here, in the wilds of *Kirby*,", 0.00, 2.40),
    ("we find *Bruce*,", 2.76, 4.05),
    ("head of *damage inspection*.", 4.26, 6.10),
    ("A customer approaches", 6.38, 7.40),
    ("with a simple question.", 7.40, 9.30),
    ("“Can you *fix it?*”", 9.52, 10.60),
    ("Bruce considers the *evidence*", 10.78, 12.22),
    ("and delivers his", 12.22, 13.46),
    ("*professional opinion*.", 13.46, 15.00),
    ("*Total loss.*", 15.24, 16.40),
    ("And so, *Bruce*", 16.62, 17.84),
    ("bids it *farewell*.", 17.84, 18.95),
    ("Can we *fix yours?*", 19.28, 20.50),
    ("Bring it in", 20.64, 21.10),
    ("for a *free estimate*.", 21.10, 22.20),
    ("Bruce will be *supervising*.", 22.40, 24.10),
]
CAP_TOP = 1470                                        # the empty band at the bottom, above Instagram's buttons
def cap_html(txt):
    parts = txt.split("*")
    return "".join(f'<span class="hl">{p}</span>' if i % 2 else p for i, p in enumerate(parts))
CSS = f"""
@font-face{{font-family:B;font-weight:900;src:url(file://{ASSETS}/fonts/Barlow-Black.ttf)}}
@font-face{{font-family:B;font-weight:800;src:url(file://{ASSETS}/fonts/Barlow-ExtraBold.ttf)}}
@font-face{{font-family:BC;src:url(file://{ASSETS}/fonts/BarlowCondensed-Black.ttf)}}
*{{margin:0;padding:0}} body{{width:{W}px;height:{H}px;background:transparent}}
.wrap{{position:absolute;left:0;right:0;text-align:center;color:#fff;text-shadow:0 6px 26px rgba(0,0,0,.65)}}
.k{{font-family:B;font-weight:800;font-size:48px;letter-spacing:.3em}}
.h{{font-family:BC;font-size:220px;line-height:.9}}
.red{{color:#ff3b44;font-size:190px}}
.s{{font-family:B;font-weight:800;font-size:40px;line-height:1.25;margin-top:14px}}
.s2{{display:inline-block;font-family:B;font-weight:900;font-size:54px;padding:18px 34px 14px;border-radius:22px;
     background:rgba(20,2,3,.55);border:2px solid rgba(255,255,255,.25)}}
.q{{display:inline-block;font-family:B;font-weight:900;font-size:86px;line-height:1.05;padding:26px 44px 22px;border-radius:30px;
    background:rgba(255,255,255,.94);color:#141414;text-shadow:none;box-shadow:0 20px 60px rgba(0,0,0,.45)}}
.cap{{display:inline-block;max-width:940px;font-family:B;font-weight:900;font-size:62px;line-height:1.12;padding:14px 30px 12px;
      border-radius:18px;background:rgba(10,2,3,.62);text-shadow:0 3px 10px rgba(0,0,0,.6)}}
.cap .hl{{color:#ff4b52}}
.end{{position:absolute;inset:0;background:radial-gradient(ellipse 800px 900px at 50% 45%,#b3121b,#4a0508 70%,#140203)}}
.end img{{display:block;width:420px;margin:0 auto}}
"""
END_HTML = f"""<div class="end"><div class="wrap" style="top:560px">
<img src="file://{ASSETS}/logo.png"/>
<div style="font-family:B;font-weight:900;font-size:64px;margin-top:40px">Can we fix yours?</div>
<div style="font-family:B;font-weight:800;font-size:40px;margin-top:10px;opacity:.9">Bruce will be supervising.</div>
<div style="font-family:BC;font-size:120px;margin-top:40px;color:#fff">FREE ESTIMATE</div>
<div style="font-family:B;font-weight:800;font-size:40px;letter-spacing:.06em">CERTIFIEDCOLLISIONSA.COM</div>
<div style="font-family:B;font-weight:800;font-size:30px;letter-spacing:.3em;margin-top:18px;opacity:.85">BANDERA · HUEBNER · KIRBY</div>
</div></div>"""
pages = {cid: f'<div class="wrap" style="top:{top}px">{html}</div>' for cid, html, a, b, top in CARDS}
pages["end"] = END_HTML
for j, (txt, s, e) in enumerate(CAPS):
    pages[f"cap{j:02d}"] = f'<div class="wrap" style="top:{CAP_TOP}px"><div class="cap">{cap_html(txt)}</div></div>'
json.dump({k: f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{v}</body></html>" for k, v in pages.items()},
          open(f"{WK}/pages.json", "w"))
run(["node", f"{HERE}/shoot.js", f"{WK}/pages.json", WK])

inputs, chains, last = ["-i", f"{WK}/base.mp4"], [], "[0]"
items = [(cid, a, b, 0.18) for cid, _, a, b, _ in CARDS] + [("end", END_START, DUR, 0.18)]
for j, (txt, s, e) in enumerate(CAPS):                 # captions sit on top of everything, quick 60 ms fades
    nxt_s = vt(CAPS[j + 1][1]) if j + 1 < len(CAPS) else DUR
    items.append((f"cap{j:02d}", vt(s), min(vt(e) + 0.15, nxt_s, DUR), 0.06))
for i, (cid, a, b, fd) in enumerate(items, 1):
    d = b - a
    inputs += ["-loop", "1", "-t", f"{d:.3f}", "-i", f"{WK}/{cid}.png"]
    chains.append(f"[{i}]format=rgba,fade=in:st=0:d={fd}:alpha=1,fade=out:st={max(d - fd, 0):.3f}:d={fd}:alpha=1,"
                  f"setpts=PTS+{a:.3f}/TB[o{i}]")
    nxt = f"[v{i}]"
    chains.append(f"{last}[o{i}]overlay=0:0:eof_action=pass{nxt}"); last = nxt
# audio: British documentary narration + Bruce's bark (music: add a soft trending sound in Instagram)
# vo.mp3 lines (s): 0-5.72 intro | 6.38-10.28 question | 10.78-14.60 opinion | 15.24-15.92 total loss
#                   16.62-18.64 farewell | 19.28-23.94 closer. The closer moves onto the end card, after the bark.
bark_at = starts["f"] + (BARK_AT_AI - AI_T0)
VO_A = (0.0, 19.0, 0.3)               # (from, to, place at) narration up to "bids it farewell"
VO_B = (19.05, 24.16, END_START + 0.25)  # "Can we fix yours? ... Bruce will be supervising."
inputs += ["-f", "lavfi", "-t", f"{DUR}", "-i", "anullsrc=r=48000:cl=stereo", "-i", f"{M}/bark.mp3", "-i", f"{M}/vo.mp3"]
na = len(items) + 1
ms = lambda s: int(round(s * 1000))
chains.append(f"[{na + 1}]atrim=0:0.62,afade=t=out:st=0.55:d=0.07,aresample=48000,aformat=channel_layouts=stereo,"
              f"volume=1.1,adelay={ms(bark_at)}|{ms(bark_at)}[bk]")
chains.append(f"[{na + 2}]aresample=48000,aformat=channel_layouts=stereo,asplit=2[va][vb]")
chains.append(f"[va]atrim={VO_A[0]}:{VO_A[1]},asetpts=PTS-STARTPTS,afade=t=out:st={VO_A[1] - VO_A[0] - 0.05}:d=0.05,"
              f"adelay={ms(VO_A[2])}|{ms(VO_A[2])}[voa]")
chains.append(f"[vb]atrim={VO_B[0]}:{VO_B[1]},asetpts=PTS-STARTPTS,adelay={ms(VO_B[2])}|{ms(VO_B[2])}[vob]")
chains.append(f"[{na}][voa][vob][bk]amix=inputs=4:duration=first:normalize=0,"
              f"loudnorm=I=-15:TP=-2:LRA=9,alimiter=limit=0.8:level=false[aout]")
run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chains), "-map", last,
     "-map", "[aout]", "-t", f"{DUR}", "-ar", "48000", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", OUT])
print("built", OUT, DUR, "s")
