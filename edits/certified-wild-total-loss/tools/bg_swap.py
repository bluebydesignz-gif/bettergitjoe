"""Put the speaker on a branded Certified background (no green screen needed).

usage: python3 tools/bg_swap.py <in.mp4> <out.mp4> <logo.png>
rembg (u2net_human_seg) finds the person each frame (mask smoothed over time, edges feathered),
then composites them over a maroon-to-red gradient with the bolted logo in the top-right corner.
Audio is copied unchanged. A green screen still gives the cleanest edges on future shoots.
"""
import sys, subprocess
import numpy as np, cv2
from rembg import new_session, remove

src, dst, logo_path = sys.argv[1:4]
W, H, FPS = 1080, 1920, 30
sess = new_session("u2net_human_seg")

y, x = np.mgrid[0:H, 0:W].astype(np.float32)
top, bottom = np.array([20, 14, 104], np.float32), np.array([8, 4, 30], np.float32)      # BGR: maroon -> near black
t = np.clip((y / H) * 0.95 + (x / W) * 0.15, 0, 1)[..., None]
bg = top * (1 - t) + bottom * t
bg += np.exp(-(((x - 540) / 560) ** 2 + ((y - 640) / 640) ** 2))[..., None] * np.array([16, 14, 96], np.float32)  # light behind the head
bg += ((np.sin((x * 0.55 + y) / 70.0) * 0.5 + 0.5)[..., None]) * 4                                              # faint brushed sheen
logo = cv2.imread(logo_path, cv2.IMREAD_UNCHANGED)
lw = 250; lh = int(logo.shape[0] * lw / logo.shape[1]); logo = cv2.resize(logo, (lw, lh), interpolation=cv2.INTER_AREA)
lx, ly = W - lw - 36, 150
a = logo[..., 3:4].astype(np.float32) / 255
bg[ly:ly + lh, lx:lx + lw] = bg[ly:ly + lh, lx:lx + lw] * (1 - a) + logo[..., :3].astype(np.float32) * a
bg = np.clip(bg, 0, 255)

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-g", "15",
                        "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", dst], stdin=subprocess.PIPE)
prev = None; n = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    img = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    m = np.asarray(remove(cv2.cvtColor(cv2.resize(img, (540, 960), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB),
                          session=sess, only_mask=True), np.float32) / 255
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
    m = m if prev is None else 0.6 * m + 0.4 * prev; prev = m           # calm edge flicker
    m = np.clip((m - 0.08) / 0.84, 0, 1)
    m = cv2.GaussianBlur(m, (0, 0), 1.6)[..., None]
    out = img.astype(np.float32) * m + bg * (1 - m)
    enc.stdin.write(np.clip(out, 0, 255).astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); enc.wait(); dec.terminate()
print(f"bg swap: {n} frames -> {dst}")
