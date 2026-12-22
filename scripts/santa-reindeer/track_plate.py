"""Track the four plate corners in every frame, so a new plate can be locked to the car.
usage: track_plate.py <src_dir> <out.json>
Each clip has one hand-marked reference frame (TL, TR, BR, BL). Every other frame is registered to it (ECC homography)."""
import sys, os, json, cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
SRC, OUT = sys.argv[1], sys.argv[2]
REF = {  # clip: (reference frame, corners, first, last)
 's2': (55, [(225.7,1041.2),(510.3,1017.2),(505.3,1122.7),(240.5,1152.3)], 28, 78),
 's3': (36, [(48,490.6),(283.3,497.8),(282.6,622.8),(57.8,609.6)], 20, 84),
 's7': (89, [(58.6,534),(306.4,465.2),(332.2,574.1),(113.5,659.9)], 28, 90),
 's8': (43, [(484.8,1065.8),(654.6,1042.4),(654.1,1115.4),(489.7,1144.6)], 40, 82),
 's9': (31, [(237.1,961.9),(379.2,957.8),(378.7,1012.8),(241,1019.9)], 1, 172),
}
PW, PH, M = 360, 180, 26
CAN = np.float32([(M,M),(M+PW,M),(M+PW,M+PH),(M,M+PH)])
SZ = (PW+2*M, PH+2*M)
def g(c, f): return cv2.cvtColor(cv2.imread(f'{SRC}/{c}/{f:04d}.jpg'), cv2.COLOR_BGR2GRAY).astype(np.float32)
def rect(im, H, s):  # H: canonical -> image
    r = cv2.warpPerspective(im, H, SZ, flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    v = cv2.warpPerspective(np.full(im.shape, 255, np.uint8), H, SZ, flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP)
    return cv2.GaussianBlur(r, (0,0), s), cv2.erode(v, np.ones((9,9), np.uint8), borderValue=255)
def fit(T, im, H, homog=True):
    cc = -1
    steps = [(cv2.MOTION_TRANSLATION, 9), (cv2.MOTION_AFFINE, 5)]+([(cv2.MOTION_HOMOGRAPHY, 3), (cv2.MOTION_HOMOGRAPHY, 1.5)] if homog else [(cv2.MOTION_AFFINE, 2)])
    for mode, s in steps:
        t = cv2.GaussianBlur(T, (0,0), s); r, v = rect(im, H, s)
        if (v > 0).mean() < .25: return H, -1, 0
        W = np.eye(3, dtype=np.float32)
        try:
            w = W if mode == cv2.MOTION_HOMOGRAPHY else W[:2]
            cc, w = cv2.findTransformECC(t, r, w.copy(), mode, (3, 80, 1e-5), v, 1)
            if mode == cv2.MOTION_HOMOGRAPHY: W = w
            else: W[:2] = w
            H = H@W; H = H/H[2,2]
        except cv2.error: return H, -1, 0
    return H.astype(np.float64), cc, float((v > 0).mean())
def corners(H): return cv2.perspectiveTransform(CAN[None], H.astype(np.float32))[0]
def run(c):
    rf, p, a, b = REF[c]; H0 = cv2.getPerspectiveTransform(CAN, np.float32(p)).astype(np.float64)
    im = g(c, rf); T = cv2.warpPerspective(im, H0, SZ, flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    res = {rf: (corners(H0).tolist(), 1., 1.)}
    for d in (1, -1):
        H, vel = H0, np.zeros(2)
        f = rf+d
        while a <= f <= b and os.path.exists(f'{SRC}/{c}/{f:04d}.jpg'):
            im = g(c, f); best = None
            for guess in (vel, vel*0, vel*1.5):
                G = np.array([[1,0,guess[0]],[0,1,guess[1]],[0,0,1]])@H
                vis = rect(im, G, 1)[1].mean()/255
                R = fit(T, im, G, homog=vis > .8)
                if best is None or R[1] > best[1]: best = R
                if best[1] > .97: break
            if best[1] < .6: break
            old = corners(H).mean(0); H = best[0]; vel = corners(H).mean(0)-old
            res[f] = (corners(H).tolist(), round(float(best[1]), 4), round(best[2], 2)); f += d
    return c, {str(k): res[k] for k in sorted(res)}
if __name__ == '__main__':
    cv2.setNumThreads(1)
    with ProcessPoolExecutor(4) as ex: R = dict(ex.map(run, REF))
    # s2: the plate is still sliding into frame here, so carry frame 38 back at the speed measured over 38 to 41
    q = {int(k): np.array(v[0]) for k, v in R['s2'].items()}; v = (q[41]-q[38]).mean(0)/3
    for f in range(32, 38): R['s2'][str(f)] = ((q[38]+(f-38)*v).tolist(), 0.99, 0.2)
    json.dump(R, open(OUT, 'w'))
    for c, r in R.items():
        k = sorted(int(i) for i in r); cc = [r[str(i)][1] for i in k]
        P = np.array([r[str(i)][0] for i in k]); j = P[1:-1]-(P[:-2]+P[2:])/2
        print(c, k[0], k[-1], 'n', len(k), 'min cc', min(cc), 'at', k[int(np.argmin(cc))], 'accel px rms', np.sqrt((j**2).mean()).round(2), 'max', np.abs(j).max().round(2))
