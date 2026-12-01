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
    ("a", "v", (0.3,), 2.2),                      # Bruce, face on
    ("b", "v", (5.0,), 1.2),                      # collar tag: Bruce Lil Wayne, Certified Collision Center
    ("c1", "p", ("IMG_0163.jpg", 1.0, 1.10, 0.5, 0.4), 1.0),
    ("c2", "p", ("IMG_0168.jpg", 1.0, 1.10, 0.5, 0.5), 1.0),
    ("c3", "p", ("IMG_0169.jpg", 1.05, 1.18, 0.4, 0.5), 1.0),
    ("c4", "p", ("IMG_0170.jpg", 1.0, 1.10, 0.3, 0.5), 1.0),
    ("c5", "p", ("IMG_0171.jpg", 1.0, 1.12, 0.6, 0.5), 0.9),
    ("d", "v", (12.9,), 2.6),                     # the patch: "Can we fix it? No, it's f**ked."
    ("e", "p", ("IMG_0181.jpg", 1.0, 1.08, 0.5, 0.6), 1.9),   # towed out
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
END_START, END_DUR = t, 2.6
DUR = round(t + END_DUR, 3)
with open(f"{WK}/list.txt", "w") as f:
    for s in segs: f.write(f"file '{s}'\n")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{WK}/list.txt",
     "-vf", f"tpad=stop_mode=clone:stop_duration={END_DUR}", *COMMON, f"{WK}/base.mp4"])

# text cards as transparent PNGs (Barlow, brand reds), shown with fades
CARDS = [  # id, html, start, end, top
    ("t1", '<div class="k">MEET</div><div class="h">BRUCE</div><div class="s">Head of damage inspection<br/>Certified Collision · Kirby</div>', 0.25, starts["b"] + 1.1, 260),
    ("t2", '<div class="q">“Can you guys<br/>fix it?”</div>', starts["c1"] + 0.1, starts["d"] - 0.05, 230),
    ("t3", '<div class="s2">Bruce’s professional opinion:</div>', starts["d"] + 0.1, starts["e"] - 0.05, 230),
    ("t4", '<div class="h red">TOTAL LOSS</div>', starts["e"] + 0.15, starts["f"] - 0.05, 300),
    ("t5", '<div class="s2">Bruce, saying goodbye.</div>', starts["f"] + 0.1, END_START - 0.05, 1380),   # low, clear of his face
]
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
.end{{position:absolute;inset:0;background:radial-gradient(ellipse 800px 900px at 50% 45%,#b3121b,#4a0508 70%,#140203)}}
.end img{{display:block;width:420px;margin:0 auto}}
"""
END_HTML = f"""<div class="end"><div class="wrap" style="top:560px">
<img src="file://{ASSETS}/logo.png"/>
<div style="font-family:B;font-weight:900;font-size:64px;margin-top:40px">Can we fix yours?</div>
<div style="font-family:B;font-weight:800;font-size:40px;margin-top:10px;opacity:.9">Bruce says bring it in.</div>
<div style="font-family:BC;font-size:120px;margin-top:40px;color:#fff">FREE ESTIMATE</div>
<div style="font-family:B;font-weight:800;font-size:40px;letter-spacing:.06em">CERTIFIEDCOLLISIONSA.COM</div>
<div style="font-family:B;font-weight:800;font-size:30px;letter-spacing:.3em;margin-top:18px;opacity:.85">BANDERA · HUEBNER · KIRBY</div>
</div></div>"""
pages = {cid: f'<div class="wrap" style="top:{top}px">{html}</div>' for cid, html, a, b, top in CARDS}
pages["end"] = END_HTML
json.dump({k: f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{v}</body></html>" for k, v in pages.items()},
          open(f"{WK}/pages.json", "w"))
run(["node", f"{HERE}/shoot.js", f"{WK}/pages.json", WK])

inputs, chains, last = ["-i", f"{WK}/base.mp4"], [], "[0]"
items = [(cid, a, b) for cid, _, a, b, _ in CARDS] + [("end", END_START, DUR)]
for i, (cid, a, b) in enumerate(items, 1):
    d = b - a
    inputs += ["-loop", "1", "-t", f"{d:.3f}", "-i", f"{WK}/{cid}.png"]
    chains.append(f"[{i}]format=rgba,fade=in:st=0:d=0.18:alpha=1,fade=out:st={max(d - 0.18, 0):.3f}:d=0.18:alpha=1,"
                  f"setpts=PTS+{a:.3f}/TB[o{i}]")
    nxt = f"[v{i}]"
    chains.append(f"{last}[o{i}]overlay=0:0:eof_action=pass{nxt}"); last = nxt
# audio: silence except Bruce's bark on the AI clip (add a trending sound in Instagram on top)
bark_at = starts["f"] + (BARK_AT_AI - AI_T0)
inputs += ["-f", "lavfi", "-t", f"{DUR}", "-i", "anullsrc=r=48000:cl=stereo", "-i", f"{M}/bark.mp3"]
na = len(items) + 1
chains.append(f"[{na + 1}]atrim=0:0.62,afade=t=out:st=0.55:d=0.07,aresample=48000,aformat=channel_layouts=stereo,"
              f"volume=1.6,adelay={int(bark_at * 1000)}|{int(bark_at * 1000)}[bk];[{na}][bk]amix=inputs=2:duration=first:normalize=0[aout]")
run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(chains), "-map", last,
     "-map", "[aout]", "-t", f"{DUR}", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", OUT])
print("built", OUT, DUR, "s")
