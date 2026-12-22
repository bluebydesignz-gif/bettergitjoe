"""Grade pass for the SantaReindeer spot: logo plate over the real plate, relight, bloom, nose glow, snow.
usage: grade.py <src_dir> <out_dir> [shot index | all] [frame step]
<src_dir>/<clip>/%04d.jpg are native 720x1280 frames extracted per clip."""
import sys, os, json, cv2, numpy as np
SRC, OUT = sys.argv[1], sys.argv[2]
which = sys.argv[3] if len(sys.argv) > 3 else 'all'
STEP = int(sys.argv[4]) if len(sys.argv) > 4 else 1
W, H, FPS = 1080, 1920, 30
cv2.setNumThreads(1)
# (start s, end s, clip, first frame, last frame, ease, base zoom, zoom focus x/y)
SHOTS = [
 (0.0, 2.0, 's1', 7, 62, 'lin', 1.00, .5, .5),
 (2.0, 4.0, 's2', 5, 65, 'lin', 1.00, .5, .6),
 (4.0, 5.0, 's3', 22, 80, 'out', 1.00, .5, .6),
 (5.0, 6.0, 's4', 25, 100, 'out', 1.00, .5, .6),
 (6.0, 7.0, 's5', 4, 60, 'out', 1.12, .5, .5),
 (7.0, 9.0, 's6', 1, 190, 'io', 1.00, .5, .6),
 (9.0, 11.0, 's7', 30, 89, 'lin', 1.00, .4, .4),
 (11.0, 12.0, 's1', 40, 64, 'lin', 1.55, .33, .66),
 (12.0, 13.0, 's2', 46, 76, 'lin', 1.25, .55, .8),
 (13.0, 14.0, 's8', 42, 80, 'lin', 1.00, .5, .6),
 (14.0, 19.5, 's9', 4, 168, 'lin', 1.10, .5, 1.0),
]
# plate corners per clip and native frame, from track_plate.py
HERE = os.path.dirname(os.path.abspath(__file__))
TR = {c: {int(k): np.float32(v[0]) for k, v in r.items()} for c, r in json.load(open(f'{HERE}/plate_track.json')).items()}
def grow(q, k): return (q-q.mean(0))*k+q.mean(0)
def make_plate():
    """Black plate, thin chrome edge, official bolted logo. Premultiplied BGRA, 0..1, as a mip chain."""
    w, h = 1440, 720
    m = np.zeros((h, w), np.uint8); r = 62
    cv2.rectangle(m, (r,0), (w-r,h), 255, -1); cv2.rectangle(m, (0,r), (w,h-r), 255, -1)
    for c in ((r,r),(w-r-1,r),(r,h-r-1),(w-r-1,h-r-1)): cv2.circle(m, c, r, 255, -1)
    inner = cv2.erode(cv2.copyMakeBorder(m, 1,1,1,1, cv2.BORDER_CONSTANT), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (29,29)))[1:-1,1:-1]
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
    face = .030+.030*(1-Y/h)+.035*np.exp(-(((X*.8+Y)-560)/170)**2)
    edge = .50+.32*np.cos(X/w*9+Y/h*4)
    a = inner[..., None]/255.
    t = (face[..., None]*np.float32([1.08,1.0,.98]))*a+(edge[..., None]*np.float32([1.03,1.0,.97]))*(1-a)
    lg = cv2.imread(f'{HERE}/../../public/santa/logo.png', -1)[24:386, 24:778]
    lw = 1250; lh = int(lw*lg.shape[0]/lg.shape[1]); lg = cv2.resize(lg, (lw, lh), interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
    x0, y0 = (w-lw)//2, (h-lh)//2; la = lg[..., 3:]
    t[y0:y0+lh, x0:x0+lw] = t[y0:y0+lh, x0:x0+lw]*(1-la)+np.clip(lg[..., :3]*1.12, 0, 1)*la
    al = m[..., None]/255.
    t = cv2.copyMakeBorder(np.dstack([t*al, al]).astype(np.float32), 16,16,16,16, cv2.BORDER_CONSTANT)
    return [t]+[cv2.resize(t, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) for k in (.5, .25, .125)]
PLATE = make_plate()
def nose_mask(im):
    f = im.astype(np.int16); m = ((f[...,2]-f[...,1] > 70) & (f[...,2]-f[...,0] > 70) & (f[...,2] > 105)).astype(np.uint8)*255
    m = cv2.morphologyEx(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5,5), np.uint8)), cv2.MORPH_CLOSE, np.ones((9,9), np.uint8))
    return cv2.GaussianBlur(m, (0,0), 1.2).astype(np.float32)/255
_c = {}; _n = {}
def native(clip, f):
    f = max(1, min(f, len(os.listdir(f'{SRC}/{clip}'))))
    if (clip, f) in _c: return _c[clip, f]
    if len(_c) > 40: _c.clear(); _n.clear()
    im = cv2.imread(f'{SRC}/{clip}/{f:04d}.jpg')
    if f in TR.get(clip, {}):   # wipe the real plate to black before anything else touches the frame
        nm = nose_mask(im) if clip in ('s2','s8','s9') else np.zeros(im.shape[:2], np.float32)
        w = np.zeros(im.shape[:2], np.uint8); cv2.fillConvexPoly(w, np.round(grow(TR[clip][f], 1.035)).astype(np.int32), 255, cv2.LINE_AA)
        k = (w/255.*(1-nm))[..., None]; im = (im*(1-k)+np.float32([12,11,11])*k).astype(np.uint8); _n[clip, f] = nm
    _c[clip, f] = im
    return im
def new_plate(clip, ks, A):
    """The new plate as seen in the output frame, averaged over the same source frames as the footage."""
    out = np.zeros((H, W, 4), np.float32); hit = False
    A3 = np.vstack([A, [0,0,1]]).astype(np.float64)
    tr = TR.get(clip, {})
    ts = [ks[0]] if len(ks) == 1 else np.linspace(ks[0]-.4, ks[-1]+.4, 6*len(ks))   # sub-frames give smooth motion blur
    for tt in ts:
        f = int(round(tt))
        if f not in tr: continue
        f2 = f+(1 if tt > f else -1); u = abs(tt-f)
        c4 = tr[f]*(1-u)+tr[f2]*u if f2 in tr else tr[f]
        q = cv2.perspectiveTransform(grow(c4, 1.055)[None].astype(np.float32), A3)[0].astype(np.float32); hit = True
        wd = np.linalg.norm(q[1]-q[0]); lv = int(np.clip(np.floor(np.log2(1440/max(wd, 1))), 0, 3)); t = PLATE[lv]; k = .5**lv
        src = np.float32([(16,16),(1456,16),(1456,736),(16,736)])*k-.5*(1-k)
        p = cv2.warpPerspective(t, cv2.getPerspectiveTransform(src, q), (W, H), flags=cv2.INTER_LINEAR)
        native(clip, f); nm = cv2.warpAffine(_n[clip, f], A, (W, H))
        out += p*(1-nm)[..., None]
    return out/len(ts) if hit else None
# antler outline at clip s1 frame 52 (native px), moved by two tracked points: tip and base
ANT = np.float32([(300,385),(276,388),(239,422),(228,449),(239,518),(234,552),(180,545),(164,571),(175,606),(148,603),(146,636),(180,673),(190,700),(164,740),(212,806),(214,913),(223,1020),(239,1082),(310,1094),(324,1020),(328,806),(330,721),(319,646),(310,486)])
AK = {1:(-40,365,-45,700),8:(16,372,11,735),14:(66,385,60,767),20:(123,385,117,809),28:(187,388,180,850),36:(244,397,244,932),44:(284,395,293,1020),52:(300,385,310,1094),60:(277,379,281,1105),66:(224,390,221,1046)}
def antler(f):
    k = sorted(AK); v = np.array([AK[i] for i in k], float)
    x0, y0, x1, y1 = [np.interp(f, k, v[:, j]) for j in range(4)]
    p = (ANT-ANT[0])*((y1-y0)/709.); p[:, 0] += (x1-x0-10*(y1-y0)/709.)*p[:, 1]/(y1-y0); p += np.float32([x0, y0])
    m = np.zeros((1280, 720), np.uint8); cv2.fillPoly(m, [p.astype(np.int32)], 255)
    m = cv2.dilate(m, np.ones((5,5), np.uint8))
    return cv2.GaussianBlur(m, (0,0), 2).astype(np.float32)/255
def ease(u, e):
    if e == 'out': return 1-(1-u)**2.2
    if e == 'io': return u*u*(3-2*u)*.6+u*.4
    return u
def blur4(x, s):  # cheap wide blur at quarter res
    q = cv2.resize(x, (W//4, H//4), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(q, (0,0), s/4), (W, H), interpolation=cv2.INTER_LINEAR)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = 1-.62*np.clip((((xx-W/2)/(W*.72))**2+((yy-H*.52)/(H*.62))**2), 0, 1)**1.5
rng = np.random.default_rng(7)
N = 210
S = dict(x=rng.uniform(0,W,N), y=rng.uniform(0,H,N), z=rng.power(.45,N), p=rng.uniform(0,6.28,N))
def snow(t):
    a = np.zeros((H//2, W//2), np.float32); b = a.copy()
    for x, y, z, p in zip(S['x'], S['y'], S['z'], S['p']):
        v = 90+430*z; r = 1.2+4.6*z
        Y = (y+v*t) % (H+60)-30; X = (x+34*np.sin(t*1.3+p)*(1+z)-40*t*z) % (W+60)-30
        big = z > .93
        cv2.circle(b if big else a, (int(X*4), int(Y*4)), int((r*(3.6 if big else 1))*4), .20 if big else .35+.5*z, -1, cv2.LINE_AA, 3)
    a = cv2.GaussianBlur(a, (0,0), 1.0); b = cv2.GaussianBlur(b, (0,0), 3.5)
    return cv2.resize(a+b, (W, H))
def nose_xy(im):  # bright orange-red foam nose, distinct from burgundy paint
    s = cv2.resize(im, (360, 640), interpolation=cv2.INTER_AREA).astype(np.int16)
    B, G, R = s[...,0], s[...,1], s[...,2]
    m = ((R > 150) & (R-G > 105) & (R-B > 105)).astype(np.uint8)
    m[:230] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3,3), np.uint8))
    n, lab, st, ce = cv2.connectedComponentsWithStats(m)
    c = [(st[i,4], i) for i in range(1, n) if st[i,4] > 25 and .55 < st[i,2]/max(st[i,3],1) < 2.6]
    if not c: return None
    i = max(c)[1]
    return ce[i][0]*3, ce[i][1]*3, np.sqrt(st[i,4]/3.14)*3
def render(si):
    t0, t1, clip, f0, f1, e, bz, zx, zy = SHOTS[si]
    n = int(round((t1-t0)*FPS)); pm = None; nz = None
    for i in range(0, n, STEP):
        T = t0+i/FPS; g = int(round(T*FPS)); u = i/n; tl = i/FPS
        a, b = (f0+(f1-f0)*ease(q, e) for q in (u, min(u+.55/n, 1)))
        ks = sorted({int(round(v)) for v in np.linspace(a, b, max(1, int(np.ceil(abs(b-a)))+1))}) if b-a > 1.2 else [int(round(a))]
        im = np.mean([native(clip, k).astype(np.float32) for k in ks], 0)
        d = np.array(im, np.float32)
        d = cv2.bilateralFilter(d, 5, 9, 3)
        z = bz+.03*u+(.16 if t0 >= 4 else .05)*np.exp(-tl*9)
        if clip == 's7': z += .10*u
        sh = (14 if t0 >= 4 else 0)*np.exp(-tl*8)
        ox, oy = sh*np.sin(T*71), sh*np.cos(T*83)
        s = 1.5*z
        tx = -(zx*W*z-zx*W)+ox; ty = -(zy*H*z-zy*H)+oy
        A = np.float32([[s,0,tx],[0,s,ty]])
        x = cv2.warpAffine(d, A, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        x = np.clip(x+.55*(x-cv2.GaussianBlur(x, (0,0), 2.2)), 0, 255)
        nx = nose_xy(x) if clip in ('s2','s8','s9') else None
        x /= 255
        L = x@np.float32([.114,.587,.299])
        mx, mn = x.max(2), x.min(2); sat = (mx-mn)/(mx+1e-3)
        red = np.clip((x[...,2]-np.maximum(x[...,0]*1.05, x[...,1]*1.25))*5.5, 0, 1)*np.clip((sat-.3)*3, 0, 1)
        m = np.clip(blur4(red, 26)*1.5, 0, 1)
        m = np.maximum(m, red)
        if clip in ('s2', 's8', 's9'):   # keep cool ceiling reflections on the hood inside the car matte
            top = {'s2': .40, 's8': .50, 's9': .50}[clip]
            m = np.maximum(m, np.clip(blur4(red, 95)*2.4-.25, 0, 1)*np.clip((yy/H-top)*9, 0, 1))
        if clip == 's1': m = np.clip(blur4(red, 14)*1.7, 0, 1)*np.clip((yy/H-.24)*9, 0, 1)
        pm = m if pm is None else pm*.6+m*.4
        m = np.maximum(pm, red*.8)[..., None]
        hi = np.clip((L-.80)/.16, 0, 1)
        hi = hi*np.clip(1-(yy/H-.60)*4, 0, 1); hi = hi[..., None]       # practical lights only, not the floor
        gray = L[..., None]
        # background: night blue, crushed, desaturated (kills the mop bucket and floor paint)
        bg = (gray*.80+x*.20)
        bg = np.power(np.clip(bg, 0, 1), 1.9)*np.float32([.66,.47,.36])*.95
        bg *= (1-.55*np.clip((yy/H-.62)/.38, 0, 1))[..., None]
        # car: rich, contrasty candy red
        car = gray+(x-gray)*1.32
        car = np.clip(car, 0, 1); car = car*car*(3-2*car)*.62+car*.42
        car *= np.float32([.92,.88,1.12])*(.80 if clip == 's2' else 1.12 if clip == 's9' else 1.0)
        y = bg*(1-m)+car*m
        if clip == 's1':   # tracked antler matte: warm rim-lit fur and bells against a night-blue shop
            am = cv2.warpAffine(antler((a+b)/2), np.float32([[s,0,tx],[0,s,ty]]), (W, H), flags=cv2.INTER_LINEAR)
            am = am*np.clip((.60-L)/.12, 0, 1)*(1-np.clip(red*1.5-.2, 0, 1)*.85)
            am = np.clip(cv2.GaussianBlur(am, (0,0), 2.2), 0, 1)[..., None]
            wall = np.power(np.clip(gray*.80+x*.20, 0, 1), 1.55)*np.float32([.80,.60,.49])
            m3 = m*(1-am)
            y = wall*(1-m3)+car*m3
            fur = np.clip(gray+(x-gray)*1.05, 0, 1)
            fur = (np.power(fur, 1.4)*1.45)*np.float32([.80,.96,1.12])
            y = y*(1-am)+fur*am
        y = y*(1-hi)+np.clip(x*np.float32([1.08,1.0,.95]), 0, 1.1)*hi
        np_ = new_plate(clip, ks, A)
        if np_ is not None: y = y*(1-np_[..., 3:])+np_[..., :3]*(.82 if clip in ('s3','s7') else .78)
        lights = np.clip(L-.78, 0, 1)*4*np.clip(1-(yy/H-.72)*5, 0, 1)
        bloom = blur4(lights, 16)*.42+blur4(lights, 70)*.50
        q = cv2.resize(lights, (W//4, H//4), interpolation=cv2.INTER_AREA)
        streak = cv2.resize(cv2.GaussianBlur(q, (0,0), sigmaX=60, sigmaY=.9), (W, H))
        y += bloom[..., None]*np.float32([1.0,.72,.50])*.75+streak[..., None]*np.float32([1.0,.55,.30])*.55
        if nx is not None: nz = nx if nz is None else tuple(.45*p+.55*q for p, q in zip(nz, nx))
        if nz is not None:
            cx, cy, r = nz
            pulse = .75+.25*np.cos((T % .5)*2*np.pi*1)        # on the 120 bpm beat
            if si == 1: pulse *= np.clip((T-3.0)/.25, 0, 1)*.8+.9*np.exp(-abs(T-4)*6)
            if si == 10: pulse *= .85
            d2 = ((xx-cx)**2+(yy-cy)**2)
            glow = np.exp(-d2/(2*(r*1.0)**2))*.55+np.exp(-d2/(2*(r*3.2)**2))*.42+np.exp(-d2/(2*(r*8)**2))*.16
            fl = np.exp(-((yy-cy)/(r*.13))**2)*np.exp(-np.abs(xx-cx)/(r*5))*.45
            y += (glow+fl)[..., None]*np.float32([.10,.16,1.0])*pulse
        y *= vig[..., None]
        y += snow(T)[..., None]*np.float32([1.0,.95,.90])*.72
        if t0 >= 4 and tl < .12: y += ((.5 if t0 in (4.0, 14.0) else .10)*(1-tl/.12))*(.35+y)
        if t0 == 0: y *= min(1, .8+tl*2)
        if T > 19.1: y *= max(0, 1-(T-19.1)/.4)
        # filmic shoulder + fine grain
        y = np.where(y > .8, .8+.2*np.tanh((y-.8)/.2), y)
        y += np.random.default_rng(g).normal(0, .011, (H, W, 1)).astype(np.float32)
        cv2.imwrite(f'{OUT}/{g:04d}.jpg', np.clip(y*255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 96])
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for s in (range(len(SHOTS)) if which == 'all' else [int(v) for v in which.split(',')]): render(s)
