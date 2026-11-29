import subprocess, numpy as np, sys
from PIL import Image
from rembg import remove, new_session
S = new_session("u2net_human_seg"); W, H = 540, 960
for a, b in ((0, 60), (598, 640)):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a / 30), "-i", "raw/proxy1080.mp4", "-frames:v", str(b - a), "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    for i, f in enumerate(fr):
        m = remove(Image.fromarray(f), session=S, only_mask=True); m.save(f"masks/m{a + i:04d}.png")
    print("ok", a, b, len(fr), flush=True)
