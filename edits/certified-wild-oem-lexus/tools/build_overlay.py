"""Overlay for Certified Wild: an adjuster refusing OEM requirements (aftermarket bumper on a 2026 Lexus).
usage: python3 tools/build_overlay.py  (run from edits/certified-wild-oem-lexus; reads edl.json + words.json)
Hook and closer = female VO with the series title; banners mirror Marcos's own words.
Brand: Barlow only (no italic serif), red #E01B22, ink #0B0B0C, chrome #C9CDD2, bolted logo. Never name an insurer.
"""
import json, html, re

E = json.load(open("edl.json")); B = {b["id"]: b for b in E["beats"]}
W = json.load(open("words.json")); DUR = E["duration"]; esc = html.escape
_W = []
for w, s, e in W:                                      # transcript tidy-ups: "$3" ",000" -> "$3,000"; "Park" -> "parts"
    if w.startswith(",") and _W and _W[-1][0].startswith("$"): _W[-1] = [_W[-1][0] + w, _W[-1][1], e]; continue
    _W.append(["parts." if w.rstrip(".") == "Park" else w, s, e])
W = _W
RED, CHROME, HOT = "#E01B22", "#C9CDD2", "#ff4a50"
st = lambda k: B[k]["start"]; en = lambda k: B[k]["end"]
def t_of(word, after=0.0):
    for w, s, e in W:
        if re.sub(r"\W", "", w).lower() == word.lower() and s >= after: return s
    raise SystemExit(f"word {word} not found after {after}")
END0 = st("tail")

# captions: Marcos only, not under the hook title or the closing slam
cap_words = [w for w in W if st("man") - 0.05 <= w[1] < st("end")]
chunks, cur = [], []
for w, s, e in cap_words:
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
    #veil {{ position: absolute; left: 0; right: 0; top: 0; height: 900px; opacity: 0;
      background: linear-gradient(180deg, rgba(0,0,0,.62) 0%, rgba(0,0,0,.35) 55%, rgba(0,0,0,0) 100%); }}
    .ttl {{ position: absolute; left: 0; right: 0; top: 270px; text-align: center; transform-origin: 50% 0%; }}
    .ttl .s {{ font-family: "Barlow"; font-weight: 900; font-size: 54px; letter-spacing: .04em; opacity: 0; text-shadow: 0 6px 22px rgba(0,0,0,.6); }}
    .ttl .r {{ display: inline-block; margin: 0 .08em; font-family: "BarlowC"; font-weight: 900; font-size: 128px; line-height: .95; text-transform: uppercase; opacity: 0;
      color: #FFFFFF; text-shadow: 0 0 28px rgba(255,60,60,.55), 0 8px 22px rgba(0,0,0,.6); }}
    .ban {{ position: absolute; left: 60px; right: 60px; top: 300px; border-radius: 34px; padding: 22px 34px 26px; opacity: 0; }}
    .ban .k {{ display: inline-block; font-family: "Barlow"; font-weight: 900; font-size: 30px; letter-spacing: .2em; padding: 6px 16px 4px;
      border-radius: 10px; background: {RED}; margin-bottom: 10px; }}
    .ban .h {{ font-family: "BarlowC"; font-weight: 900; font-size: 70px; line-height: .98; text-transform: uppercase; }}
    .ban .h b {{ color: {HOT}; }}
    .sk {{ position: absolute; left: 50px; right: 50px; top: 236px; border-radius: 34px; padding: 18px 30px 14px; opacity: 0; }}
    .sk .k {{ display: inline-block; font-family: "Barlow"; font-weight: 900; font-size: 28px; letter-spacing: .2em; padding: 6px 16px 4px;
      border-radius: 10px; background: {RED}; }}
    .sk svg {{ display: block; width: 900px; height: 300px; margin: 4px auto 0; overflow: visible; }}
    .sk .d {{ fill: none; stroke: #fff; stroke-width: 5; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 1; stroke-dashoffset: 1; }}
    .sk .d.r {{ stroke: {HOT}; }}
    .sk .d.ghost {{ stroke: {CHROME}; stroke-width: 3; opacity: .55; }}
    .sk text {{ font-family: "Barlow"; font-weight: 900; font-size: 40px; fill: #fff; letter-spacing: .06em; }}
    .sk .t {{ opacity: 0; }}
    .sk .r2 {{ fill: {HOT}; }}
    .sk .stamp {{ opacity: 0; transform-box: fill-box; transform-origin: 50% 50%; }}
    .sk .stamp rect {{ fill: rgba(224,27,34,.18); stroke: {HOT}; stroke-width: 6; }}
    .sk .stamp text {{ font-family: "BarlowC"; font-size: 62px; fill: {HOT}; letter-spacing: .08em; }}
    #letter {{ position: absolute; left: 140px; right: 140px; top: 270px; background: #FBFAF6; color: #1c1c1f; border-radius: 10px;
      padding: 34px 40px 40px; transform: rotate(-3deg); opacity: 0; box-shadow: 0 30px 70px rgba(0,0,0,.55); }}
    #letter .lh {{ font-family: "Barlow"; font-weight: 800; font-size: 28px; letter-spacing: .18em; color: #7a7a80; border-bottom: 3px solid #e3e0d8;
      padding-bottom: 14px; margin-bottom: 18px; }}
    #letter .lt {{ font-family: "Barlow"; font-weight: 800; font-size: 38px; line-height: 1.18; }}
    #letter .lt span {{ opacity: 0; }}
    #letter .lt span.hl {{ background: linear-gradient(transparent 55%, rgba(224,27,34,.35) 55%); }}
    #cap-stage {{ position: absolute; left: 70px; right: 70px; top: 1290px; height: 0; }}
    .cap {{ position: absolute; left: 0; right: 0; top: 0; display: flex; justify-content: center; opacity: 0; }}
    .cap .glass {{ padding: 16px 34px 18px; border-radius: 30px; font-family: "Barlow"; font-weight: 900; font-size: 66px;
      line-height: 1.05; text-transform: uppercase; white-space: nowrap; }}
    .cap .w {{ display: inline-block; margin: 0 .12em; }}
    .cap .w.cw {{ font-family: "BarlowC"; font-size: 84px; vertical-align: -4px; }}
    #endcard {{ position: absolute; left: 70px; right: 70px; top: 760px; border-radius: 44px; padding: 34px 40px 36px; text-align: center; opacity: 0; }}
    #endcard img {{ width: 400px; height: auto; display: block; margin: 0 auto 10px; }}
    #endcard .e {{ opacity: 0; }}
    #e1 {{ font-family: "Barlow"; font-weight: 700; font-size: 38px; }}
    #e2 {{ font-family: "BarlowC"; font-weight: 900; font-size: 98px; line-height: .95; color: {HOT}; }}
    #e3 {{ font-family: "Barlow"; font-weight: 800; font-size: 36px; letter-spacing: .08em; margin-top: 8px; }}
    #e4 {{ font-family: "Barlow"; font-weight: 800; font-size: 28px; letter-spacing: .14em; color: {CHROME}; margin-top: 12px; }}
"""
BANS = [("b1", "Certified Wild", "Adjuster refuses to follow|<b>OEM requirements</b>", t_of("adjuster") - 0.15, en("adj4"))]

# hand-drawn sketches of what he is explaining (white line art that draws itself, red for the problem).
# Every label mirrors his words. viewBox 900x300; .d = stroke that draws, .r = red stroke, .t = text that fades in.
D = 'class="d" pathLength="1"'
R = 'class="d r" pathLength="1"'
SK = [
 ("s1", "Aftermarket parts", st("made") + 0.05, en("fit"), f"""
   <path {D} d="M40 80 H210 V170 H40"/><path {D} d="M210 80 H360 Q392 80 392 112 V170 H210"/>
   <path {D} d="M60 170 Q105 125 150 170"/>
   <text class="t" x="215" y="232" text-anchor="middle">OEM</text>
   <path {D} d="M335 30 l14 16 l28 -34" style="stroke-width:7"/>
   <path {D} d="M500 80 H670 V170 H500"/><path {R} d="M694 96 H844 Q876 96 876 128 V190 H694 Z"/>
   <path {D} d="M520 170 Q565 125 610 170"/>
   <path {R} d="M674 70 V200" style="stroke-width:3"/><path {R} d="M690 70 V200" style="stroke-width:3"/>
   <text class="t" x="690" y="252" text-anchor="middle">AFTERMARKET</text>
   <path {R} d="M820 18 l34 34 M854 18 l-34 34" style="stroke-width:7"/>""",
  [("#s1 .r", t_of("gaps", st("fit")) - 0.1)]),
 ("s2", "The proof", st("qtr1") + 0.05, en("qtr2"), f"""
   <path {D} d="M120 40 H390 V270 H120" style="stroke-width:6"/>
   <path {D} d="M150 70 Q250 60 360 75" style="stroke-width:3;opacity:.6"/>
   <path {R} d="M470 58 H780 V288 H470 Z" style="stroke-width:6"/>
   <path {R} d="M400 160 H460 M400 160 l14 -10 M400 160 l14 10 M460 160 l-14 -10 M460 160 l-14 10" style="stroke-width:5"/>
   <text class="t r2" x="430" y="128" text-anchor="middle">1/4 in</text>
   <text class="t" x="255" y="300" text-anchor="middle" style="font-size:30px">FENDER</text>
   <text class="t" x="625" y="40" text-anchor="middle" style="font-size:30px">BUMPER</text>""",
  [("#s2 .r", t_of("quarter") - 0.1), ("#s2 .r2", t_of("inch") - 0.1)]),
 ("s3", "Safety", st("adas1") + 0.05, en("safe"), f"""
   <path {D} d="M60 215 L92 160 Q140 112 240 108 L400 104 Q470 104 515 150 L600 168 Q628 174 628 205 V222 H60 Z"/>
   <path {D} d="M120 222 a34 34 0 0 1 68 0 M470 222 a34 34 0 0 1 68 0"/>
   <circle class="d" pathLength="1" cx="154" cy="226" r="24"/><circle class="d" pathLength="1" cx="504" cy="226" r="24"/>
   <path {D} d="M250 112 L262 158 H430 Q420 122 395 110"/>
   <circle class="d r" pathLength="1" cx="626" cy="196" r="9"/>
   <path class="d ghost" pathLength="1" d="M640 196 H880 M640 196 L880 150 M640 196 L880 242"/>
   <path {R} d="M640 200 L850 292 M640 200 L888 262" style="stroke-width:5"/>
   <text class="t" x="640" y="120" style="font-size:30px">ADAS SENSOR</text>
   <g class="stamp"><rect x="300" y="18" width="300" height="78" rx="10"/><text x="450" y="74" text-anchor="middle">NOT SAFE</text></g>""",
  [("#s3 .r", t_of("sitting", st("adas2") - 0.3) - 0.1)]),
 ("s4", "Out of pocket", st("pay1") + 0.05, en("pay3"), f"""
   <path {D} d="M270 20 H630 V270 l-30 -16 l-30 16 l-30 -16 l-30 16 l-30 -16 l-30 16 l-30 -16 l-30 16 l-30 -16 l-30 16 l-30 -16 l-30 16 Z"/>
   <text class="t" x="300" y="78" style="font-size:34px">YOUR DEDUCTIBLE</text>
   <path {D} d="M300 100 H600" style="stroke-width:2;opacity:.5"/>
   <text class="t r2" x="300" y="170" style="font-size:72px">+ $3,000</text>
   <path {R} d="M300 190 H600" style="stroke-width:5"/>
   <text class="t" x="300" y="236" style="font-size:34px">OEM PARTS</text>""",
  [("#s4 .r", t_of("above") - 0.1), ("#s4 .r2", t_of("pay", st("pay1")) - 0.05)]),
]
body = '    <div id="ov">\n      <div id="veil"></div>\n'
body += ('      <div class="ttl" id="hk"><div class="s" id="h1">What’s</div><div><span class="r" id="h2">Certified</span><span class="r" id="h3">Wild</span></div><div class="s" id="h4">this week?</div></div>\n')
for i, k, h, *_ in BANS:
    body += f'      <div class="ban glass" id="{i}"><div class="k">{esc(k.upper())}</div><div class="h">{"<br />".join(h.split("|"))}</div></div>\n'
for i, k, a, b, svg, _ in SK:
    body += f'      <div class="sk glass" id="{i}"><div class="k">{esc(k.upper())}</div><svg viewBox="0 0 900 300">{svg}</svg></div>\n'
body += ('      <div class="ttl" id="fin"><div class="s" id="f1">Now that is</div><div><span class="r" id="f2">Certified</span><span class="r" id="f3">Wild</span></div></div>\n')
body += '      <div id="cap-stage">\n'
js = []; A = lambda s: js.append("      " + s)
# hook: series title on the VO's words
hw = {k: t_of(k.replace("'", "")) for k in ("what's", "certified", "wild", "this")}
A('tl.fromTo("#veil", {opacity: 0}, {opacity: 1, duration: 0.35}, 0);')
for sel, t, big in (("#h1", hw["what's"], 0), ("#h2", hw["certified"], 1), ("#h3", hw["wild"], 1), ("#h4", hw["this"], 0)):
    frm = '{opacity: 0, y: 40, scale: 1.18, filter: "blur(16px)"}' if big else '{opacity: 0, y: 38, filter: "blur(14px)"}'
    A(f'tl.fromTo("{sel}", {frm}, {{opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: 0.5, ease: "cubic.out"}}, {t - 0.1:.2f});')
A(f'tl.to("#hk", {{y: -120, scale: 0.38, opacity: 0, duration: 0.45, ease: "power3.in"}}, {st("man") + 0.05:.2f});')
A(f'tl.to("#veil", {{opacity: 0, duration: 0.5}}, {st("man") + 0.15:.2f});')
# banners
for i, k, h, a, b in BANS:
    A(f'tl.fromTo("#{i}", {{opacity: 0, y: -50, scale: 0.94}}, {{opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "back.out(1.7)"}}, {a:.2f});')
    A(f'tl.to("#{i}", {{opacity: 0, y: -40, duration: 0.28, ease: "power2.in"}}, {b - 0.3:.2f});')
# sketches: card in, white lines draw, red parts draw on his key word, labels fade in
for i, k, a, b, svg, acc in SK:
    A(f'tl.fromTo("#{i}", {{opacity: 0, y: -40, scale: 0.95}}, {{opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.6)"}}, {a:.2f});')
    A(f'tl.to("#{i} .d:not(.r)", {{strokeDashoffset: 0, duration: 0.55, stagger: 0.09, ease: "power1.inOut"}}, {a + 0.25:.2f});')
    A(f'tl.to("#{i} .t:not(.r2)", {{opacity: 1, duration: 0.25, stagger: 0.12}}, {a + 0.6:.2f});')
    for sel, t in acc:
        if sel.endswith(".r2"): A(f'tl.fromTo("{sel}", {{opacity: 0, scale: 1.3}}, {{opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)"}}, {t:.2f});')
        else: A(f'tl.to("{sel}", {{strokeDashoffset: 0, duration: 0.5, stagger: 0.08, ease: "power2.out"}}, {t:.2f});')
    A(f'tl.to("#{i}", {{opacity: 0, y: -30, duration: 0.28, ease: "power2.in"}}, {b - 0.3:.2f});')
A(f'tl.fromTo("#s3 .stamp", {{opacity: 0, scale: 1.8, rotation: -14}}, {{opacity: 1, scale: 1, rotation: -6, duration: 0.25, ease: "power4.in"}}, {t_of("safe", st("safe")) - 0.05:.2f});')
# closing slam
ft = {k: t_of(k, st("end")) for k in ("now", "certified", "wild")}
A(f'tl.fromTo("#veil", {{opacity: 0}}, {{opacity: 1, duration: 0.3, immediateRender: false}}, {st("end"):.2f});')
A(f'tl.fromTo("#f1", {{opacity: 0, y: 38}}, {{opacity: 1, y: 0, duration: 0.4, ease: "cubic.out"}}, {ft["now"] - 0.1:.2f});')
for sel, t in (("#f2", ft["certified"]), ("#f3", ft["wild"])):
    A(f'tl.fromTo("{sel}", {{opacity: 0, scale: 1.6}}, {{opacity: 1, scale: 1, duration: 0.3, ease: "power4.in"}}, {t - 0.12:.2f});')
A(f'tl.fromTo("#fin", {{x: 0}}, {{keyframes: [{{x: -10}}, {{x: 9}}, {{x: -5}}, {{x: 0}}], duration: 0.24, ease: "none"}}, {ft["wild"] + 0.2:.2f});')
A(f'tl.to(["#fin", "#veil"], {{opacity: 0, duration: 0.3}}, {END0 - 0.05:.2f});')
# captions
for i, ch in enumerate(chunks):
    s = ch[0][1]; e = ch[-1][2] + 0.5
    e = max(e, s + 0.7)
    if i + 1 < len(chunks): e = min(e, chunks[i + 1][0][1] - 0.06)
    e = min(e, st("end") - 0.05)
    words = "".join(f'<span class="w{" cw" if re.sub(chr(92)+"W","",w).lower() in ("certified","wild") else ""}" id="c{i}w{j}">{esc(re.sub(r"[,.]$", "", w))}</span>'
                    for j, (w, _, _) in enumerate(ch))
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
push = []   # steady frame: no per-shot push-ins (Joe: the zooming throws the video off)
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
      #base {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; transform-origin: 50% 35%; z-index: 1; }}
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
{chr(10).join(push)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""")
json.dump({"title": [hw["what's"] - 0.1, hw["certified"] - 0.1, hw["wild"] - 0.1], "stamp": ft["wild"] - 0.4,
           "myth": BANS[0][3], "list": SK[-1][2], "rows": [x[2] for x in SK[:-1]] + [t_of("safe", st("safe")) - 0.05],
           "end": END0}, open("cues.json", "w"), indent=1)
print(f"overlay: {len(chunks)} caption chunks, {DUR}s")
