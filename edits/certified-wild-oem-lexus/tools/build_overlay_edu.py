"""Overlay for the OEM vs aftermarket educational video (not a Certified Wild episode).
usage: python3 tools/build_overlay_edu.py  (run from edits/certified-wild-oem-lexus; reads edl.json + words.json)
Real office background throughout. White line drawings (hf/assets/draw/d0-d8.png) draw on while he explains,
each with a short description in his own words. Captions on his chest, end card on his frozen last frame.
Brand: Barlow, red #E01B22, chrome #C9CDD2, bolted logo. Never name an insurer.
"""
import json, html, re

E = json.load(open("edl.json")); B = {b["id"]: b for b in E["beats"]}
W = json.load(open("words.json")); DUR = E["duration"]; esc = html.escape
_W = []
for w, s, e in W:                                    # transcript tidy-ups
    if w.startswith(",") and _W and _W[-1][0].startswith("$"): _W[-1] = [_W[-1][0] + w, _W[-1][1], e]; continue
    w = {"ADOS": "ADAS", "Well,": "While", "Park": "parts", "Park.": "parts."}.get(w, w)
    _W.append([w, s, e])
W = _W
RED, CHROME, HOT = "#E01B22", "#C9CDD2", "#ff4a50"
st = lambda k: B[k]["start"]; en = lambda k: B[k]["end"]
def t_of(word, after=0.0):
    for w, s, e in W:
        if re.sub(r"\W", "", w).lower() == word.lower() and s >= after: return s
    raise SystemExit(f"word {word} not found after {after}")
END0 = st("tail")

# drawings: (image, description with *emphasis*, show from, until)
DR = [("d0", "Refuses to follow *OEM requirements*", st("adj1"), en("adj4")),
      ("d1", "Your policy: *like kind and quality* parts", st("pol1"), en("pol2")),
      ("d2", "*Aftermarket* parts · *salvage* parts", st("lang"), en("salv")),
      ("d3", "Not *crash tested* · the OEMs won’t stand behind it", st("cert1"), en("cert3")),
      ("d4", "Not made the same · *the gaps are different*", st("made"), en("fit")),
      ("d5", "A *quarter inch gap* on the side", st("qtr1"), en("qtr2")),
      ("d6", "*ADAS sensor* on the front bumper · *not safe to drive*", st("adas1"), en("safe")),
      ("d7", "Aftermarket parts? *We can’t warranty it*", st("war1"), en("war2")),
      ("d8", "*$3,000* above your deductible", st("pay1"), en("pay3"))]
def emph(t): return "".join(f"<b>{esc(p)}</b>" if i % 2 else esc(p) for i, p in enumerate(t.split("*")))

# captions: Marcos's words, chunks of up to 3-4 words
chunks, cur = [], []
for w, s, e in W:
    if s >= END0 - 0.05: break
    full = len(cur) == 4 or (len(cur) == 3 and sum(len(x[0]) for x in cur) + len(w) > 17)
    cut = any(cur and cur[-1][1] < b["start"] <= s + 0.05 for b in E["beats"])
    if cur and (full or cut or s - cur[-1][2] > 0.3 or re.search(r"[,.?!]$", cur[-1][0])):
        chunks.append(cur); cur = []
    cur.append((w, s, e))
if cur: chunks.append(cur)

css = f"""
    @font-face {{ font-family: "Barlow"; font-weight: 900; src: url("assets/fonts/Barlow-Black.ttf"); }}
    @font-face {{ font-family: "Barlow"; font-weight: 800; src: url("assets/fonts/Barlow-ExtraBold.ttf"); }}
    @font-face {{ font-family: "Barlow"; font-weight: 700; src: url("assets/fonts/Barlow-Bold.ttf"); }}
    @font-face {{ font-family: "BarlowC"; font-weight: 900; src: url("assets/fonts/BarlowCondensed-Black.ttf"); }}
    #ov {{ position: absolute; inset: 0; color: #fff; overflow: hidden; }}
    .glass {{ background: rgba(11,11,12,.6); backdrop-filter: blur(24px) saturate(1.45); -webkit-backdrop-filter: blur(24px) saturate(1.45);
      border: 2px solid rgba(255,255,255,.43); box-shadow: inset 0 2px 0 rgba(255,255,255,.28), 0 18px 50px rgba(0,0,0,.35); }}
    #scrim {{ position: absolute; left: 0; right: 0; top: 0; height: 820px; opacity: 0;
      background: linear-gradient(180deg, rgba(0,0,0,.78) 0%, rgba(0,0,0,.62) 55%, rgba(0,0,0,0) 100%); }}
    #topic {{ position: absolute; left: 0; right: 0; top: 250px; text-align: center; opacity: 0; }}
    #topic .a {{ font-family: "BarlowC"; font-weight: 900; font-size: 112px; line-height: .95; text-transform: uppercase; }}
    #topic .a b {{ color: {HOT}; }}
    #topic .b {{ font-family: "Barlow"; font-weight: 800; font-size: 40px; letter-spacing: .06em; margin-top: 14px; color: {CHROME}; }}
    .dr {{ position: absolute; left: 50px; right: 50px; top: 196px; text-align: center; opacity: 0; }}
    .dr .lb {{ font-family: "Barlow"; font-weight: 900; font-size: 44px; line-height: 1.1; text-transform: uppercase;
      text-shadow: 0 4px 16px rgba(0,0,0,.7); }}
    .dr .lb b {{ color: {HOT}; }}
    .dr .im {{ display: block; margin: 22px auto 0; max-width: 960px; max-height: 380px; width: auto; height: auto;
      filter: drop-shadow(0 0 2px rgba(255,255,255,.55)) drop-shadow(0 3px 10px rgba(0,0,0,.8)); clip-path: inset(0 100% 0 0); }}
    #cap-stage {{ position: absolute; left: 70px; right: 70px; top: 1290px; height: 0; }}
    .cap {{ position: absolute; left: 0; right: 0; top: 0; display: flex; justify-content: center; opacity: 0; }}
    .cap .glass {{ padding: 16px 34px 18px; border-radius: 30px; font-family: "Barlow"; font-weight: 900; font-size: 66px;
      line-height: 1.05; text-transform: uppercase; white-space: nowrap; }}
    .cap .w {{ display: inline-block; margin: 0 .12em; }}
    #endcard {{ position: absolute; left: 70px; right: 70px; top: 760px; border-radius: 44px; padding: 34px 40px 36px; text-align: center; opacity: 0; }}
    #endcard img {{ width: 400px; height: auto; display: block; margin: 0 auto 10px; }}
    #endcard .e {{ opacity: 0; }}
    #e1 {{ font-family: "Barlow"; font-weight: 700; font-size: 38px; }}
    #e2 {{ font-family: "BarlowC"; font-weight: 900; font-size: 98px; line-height: .95; color: {HOT}; }}
    #e3 {{ font-family: "Barlow"; font-weight: 800; font-size: 36px; letter-spacing: .08em; margin-top: 8px; }}
    #e4 {{ font-family: "Barlow"; font-weight: 800; font-size: 28px; letter-spacing: .14em; color: {CHROME}; margin-top: 12px; }}
"""
body = '    <div id="ov">\n      <div id="scrim"></div>\n'
body += ('      <div id="topic"><div class="a">OEM <b>vs</b> aftermarket</div>'
         '<div class="b">WHAT YOUR POLICY MEANS FOR YOUR REPAIR</div></div>\n')
for i, lb, a, b in DR:
    body += f'      <div class="dr" id="{i}"><div class="lb">{emph(lb)}</div><img class="im" src="assets/draw/{i}.png" alt="" /></div>\n'
body += '      <div id="cap-stage">\n'
js = []; A = lambda s: js.append("      " + s)

# topic title over his intro, then the scrim stays up only while a drawing is on screen
t0 = st("intro") + 0.2
A(f'tl.fromTo("#scrim", {{opacity: 0}}, {{opacity: 1, duration: 0.35}}, {t0:.2f});')
A(f'tl.fromTo("#topic", {{opacity: 0, y: 40, filter: "blur(12px)"}}, {{opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "cubic.out"}}, {t0:.2f});')
A(f'tl.to("#topic", {{opacity: 0, y: -40, duration: 0.35, ease: "power2.in"}}, {en("man") - 0.4:.2f});')
A(f'tl.to("#scrim", {{opacity: 0, duration: 0.35}}, {en("man") - 0.3:.2f});')
for i, lb, a, b in DR:
    A(f'tl.to("#scrim", {{opacity: 1, duration: 0.3}}, {a - 0.05:.2f});')
    A(f'tl.fromTo("#{i}", {{opacity: 0}}, {{opacity: 1, duration: 0.2}}, {a:.2f});')
    A(f'tl.fromTo("#{i} .lb", {{y: 24, opacity: 0}}, {{y: 0, opacity: 1, duration: 0.35, ease: "back.out(1.8)"}}, {a + 0.05:.2f});')
    A(f'tl.to("#{i} .im", {{clipPath: "inset(0 0% 0 0)", duration: 1.1, ease: "power1.inOut"}}, {a + 0.15:.2f});')   # draws on left to right
    A(f'tl.to("#{i}", {{opacity: 0, duration: 0.25}}, {b - 0.25:.2f});')
    A(f'tl.to("#scrim", {{opacity: 0, duration: 0.3}}, {b - 0.2:.2f});')
# captions
for i, ch in enumerate(chunks):
    s = ch[0][1]; e = ch[-1][2] + 0.5
    e = max(e, s + 0.7)
    if i + 1 < len(chunks): e = min(e, chunks[i + 1][0][1] - 0.06)
    e = min(e, END0 - 0.05)
    words = "".join(f'<span class="w" id="c{i}w{j}">{esc(re.sub(r"[,.]$", "", w))}</span>' for j, (w, _, _) in enumerate(ch))
    body += f'        <div id="cap-{i}" class="cap"><div class="glass">{words}</div></div>\n'
    A(f'tl.fromTo("#cap-{i}", {{opacity: 0, scale: 0.86, y: 22}}, {{opacity: 1, scale: 1, y: 0, duration: 0.25, ease: "back.out(2.4)"}}, {s - 0.04:.2f});')
    for j, (w, ws, we) in enumerate(ch):
        A(f'tl.set("#c{i}w{j}", {{color: "#FF2129"}}, {ws:.2f}); tl.set("#c{i}w{j}", {{color: "#ffffff"}}, {max(we, ws + 0.12):.2f});')
    A(f'tl.to("#cap-{i}", {{opacity: 0, duration: 0.1}}, {e - 0.1:.2f}); tl.set("#cap-{i}", {{visibility: "hidden"}}, {e:.2f});')
body += """      </div>
      <div id="endcard" class="glass">
        <img id="e0" class="e" src="assets/logo.png" alt="Certified Collision Center" />
        <div id="e1" class="e">Visit our website for a</div>
        <div id="e2" class="e">FREE ESTIMATE</div>
        <div id="e3" class="e">CERTIFIEDCOLLISIONSA.COM</div>
        <div id="e4" class="e">BANDERA · HUEBNER · KIRBY</div>
      </div>
    </div>"""
A(f'tl.fromTo("#endcard", {{opacity: 0, y: 260}}, {{opacity: 1, y: 0, duration: 0.6, ease: "back.out(1.4)"}}, {END0 + 0.05:.2f});')
for k, sel in enumerate(("#e0", "#e1", "#e2", "#e3", "#e4")):
    A(f'tl.fromTo("{sel}", {{opacity: 0, y: 30}}, {{opacity: 1, y: 0, duration: 0.4, ease: "cubic.out"}}, {END0 + 0.3 + 0.11 * k:.2f});')

open("hf/compositions/overlay.html", "w").write(f"""<template>
  <style>{css}  </style>
  <div id="root" data-composition-id="overlay" data-width="1080" data-height="1920">
{body}
  </div>
  <script>
    (() => {{
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
      window.__timelines["overlay"] = tl;
    }})();
  </script>
</template>
""")
open("hf/index.html", "w").write(f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #0B0B0C; }}
      #root {{ position: relative; width: 100%; height: 100%; overflow: hidden; }}
      #base {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; z-index: 1; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <video id="base" class="clip" src="assets/base.mp4" data-start="0" data-duration="{DUR}" data-track-index="0"
        playsinline data-has-audio="true" data-volume="1"></video>
      <div id="overlay" data-composition-id="overlay" data-composition-src="compositions/overlay.html" data-start="0" data-duration="{DUR}"
        data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:2"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""")
starts = [x[2] for x in DR]
json.dump({"title": [t0, t0 + 0.15, t0 + 0.3], "stamp": t_of("safe", st("safe")) - 0.4, "myth": starts[0],
           "list": starts[-1], "rows": starts[1:-1], "end": END0}, open("cues.json", "w"), indent=1)
print(f"overlay: {len(DR)} drawings, {len(chunks)} caption chunks, {DUR}s")
