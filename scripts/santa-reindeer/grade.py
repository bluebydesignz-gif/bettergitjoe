"""Grade pass for the SantaReindeer spot: plate blur, relight, bloom, nose glow, snow.
usage: grade.py <src_dir> <out_dir> [shot index | all] [frame step]
<src_dir>/<clip>/%04d.jpg are native 720x1280 frames extracted per clip."""
import sys, os, cv2, numpy as np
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
 (14.0, 19.5, 's9', 4, 168, 'lin', 1.00, .5, .5),
]
# plate keyframes, in 360x640 space: frame: cx, cy, w, h, angle
PL = {
 's2': {28:(178,740,170,64,-2),34:(178,668,168,64,-2),37:(178,638,165,64,-2),43:(180,603,152,64,-3),49:(184,572,148,64,-3),55:(184,542,142,64,-4),61:(184,522,139,62,-4),67:(184,499,134,62,-4),70:(184,476,131,62,-4),72:(184,467,130,62,-4),74:(184,458,128,62,-4),78:(184,441,126,62,-4)},
 's3': {1:(-8,118,205,120,2),8:(-2,132,195,115,2),15:(12,158,185,106,2),22:(38,200,165,90,2),29:(67,242,132,76,2),36:(84,278,118,68,2),43:(101,304,108,58,2),50:(115,324,98,55,2),57:(126,342,92,50,2),64:(144,355,85,48,2),71:(159,361,80,44,2),78:(169,372,75,42,2),84:(174,378,72,41,2)},
 's7': {1:(211,368,46,38,-8),9:(206,356,44,38,-8),17:(199,343,44,38,-8),25:(192,331,44,36,-8),33:(190,319,44,38,-8),41:(178,309,46,38,-8),49:(167,296,50,40,-8),57:(161,282,56,46,-9),65:(150,278,68,50,-10),73:(135,271,80,58,-10),81:(124,276,108,74,-11),89:(100,281,140,94,-12)},
 's8': {24:(345,690,112,52,-3),29:(318,618,110,54,-3),36:(298,571,96,52,-3),43:(285,547,90,50,-3),50:(270,530,86,48,-3),57:(254,511,80,44,-3),64:(244,498,76,43,-2),71:(237,491,74,42,-2),78:(235,486,72,40,-2),84:(234,483,71,40,-2)},
 's9': {1:(78,547,88,48,3),16:(121,530,82,40,1),31:(154,493,76,38,0),46:(172,470,70,36,0),61:(189,446,62,34,0),76:(183,429,56,32,0),91:(176,408,52,30,0),106:(178,402,50,29,0),121:(179,402,48,28,0),136:(181,403,46,28,0),151:(182,399,45,28,0),166:(184,386,45,28,0),179:(184,384,45,28,0)},
}
def plate(clip, f):
    if clip not in PL: return None
    k = sorted(PL[clip])
    if f < k[0]: return None
    a = np.array([PL[clip][i] for i in k], float)
    return [np.interp(f, k, a[:, j]) for j in range(5)]
def snap(im, p, area=1.0):
    """Recentre a keyframed box on the bright, unsaturated plate inside the dark grille."""
    cx, cy, w, h = [v*2 for v in p[:4]]
    x0, y0 = int(max(cx-w*.95, 0)), int(max(cy-h*1.15, 0)); x1, y1 = int(min(cx+w*.95, 720)), int(min(cy+h*1.15, 1280))
    r = cv2.GaussianBlur(im[y0:y1, x0:x1], (0,0), 1.2)
    if r.size == 0: return p
    mx, mn = r.max(2).astype(int), r.min(2).astype(int)
    m = ((mx > 95) & (mx-mn < 70)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9,15), np.uint8))
    n, _, st, _ = cv2.connectedComponentsWithStats(m)
    best = [(st[i,4], i) for i in range(1, n) if .5*w < st[i,2] < 1.25*w and .45*h < st[i,3] < 1.4*h]
    if not best: return p
    i = max(best)[1]
    q = list(p); q[0] = (x0+st[i,0]+st[i,2]/2)/2; q[1] = (y0+st[i,1]+st[i,3]/2)/2
    return q
_c = {}
def native(clip, f):
    f = max(1, min(f, len(os.listdir(f'{SRC}/{clip}'))))
    if (clip, f) in _c: return _c[clip, f]
    im = cv2.imread(f'{SRC}/{clip}/{f:04d}.jpg')
    p = plate(clip, f)
    if p and (clip in ('s8', 's9') or (clip == 's2' and f >= 46)): p = snap(im, p)
    if p:
        cx, cy, w, h, ang = p[0]*2, p[1]*2, p[2]*2, p[3]*2, p[4]
        m = np.zeros(im.shape[:2], np.uint8)
        box = cv2.boxPoints(((cx, cy), (w*1.13+6, h*1.18+6), ang)).astype(np.int32)
        cv2.fillConvexPoly(m, box, 255)
        # destroy the characters first (average to a few cells), then smooth
        s = max(int(w/3.2), 8)
        x0, x1, y0, y1 = [int(v) for v in (max(cx-w,0), min(cx+w,720), max(cy-w,0), min(cy+w,1280))]
        if x1 > x0+4 and y1 > y0+4:
            roi = im[y0:y1, x0:x1]
            pm = cv2.resize(roi, (max((x1-x0)//s,1), max((y1-y0)//s,1)), interpolation=cv2.INTER_AREA)
            bl = cv2.GaussianBlur(cv2.resize(pm, (x1-x0, y1-y0), interpolation=cv2.INTER_CUBIC), (0,0), s/2.5)
            a = cv2.GaussianBlur(m, (0,0), 2.5)[y0:y1, x0:x1, None]/255.
            im[y0:y1, x0:x1] = (roi*(1-a)+bl*a).astype(np.uint8)
    if len(_c) > 40: _c.clear()
    _c[clip, f] = im
    return im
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
        x = cv2.warpAffine(d, np.float32([[s,0,tx],[0,s,ty]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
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
