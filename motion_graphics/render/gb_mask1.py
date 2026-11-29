import subprocess, numpy as np, sys, os
from PIL import Image
from rembg import remove, new_session
S = new_session("birefnet-general"); W, H = 720, 1280
a, b = int(sys.argv[1]), int(sys.argv[2])
for i in range(a, b):
    out = f"masks2/m{i:04d}.png"
    if os.path.exists(out): continue
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{i / 30:.4f}", "-i", "raw/proxy1080.mp4", "-frames:v", "1", "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    remove(Image.fromarray(np.frombuffer(raw, np.uint8).reshape(H, W, 3)), session=S, only_mask=True).save(out)
print("ok", a, b, flush=True)
