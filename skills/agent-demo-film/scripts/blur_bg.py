"""Blurs the background of a webcam take locally, with RobustVideoMatting (ONNX) on CPU.

    python blur_bg.py IN.mp4 OUT.mp4 [--ffmpeg PATH] [--ratio 0.6] [--blur 25] [--provider cpu|dml|cuda]

Audio is copied through untouched, so run it on the raw take before transcribing and cutting.
Nothing leaves the machine.

Setup, once (PowerShell; the model is 15 MB, RVM is GPL-3.0, and the output video isn't affected):

    python -m venv blur-venv
    blur-venv\\Scripts\\python.exe -m pip install onnxruntime opencv-python-headless numpy
    Invoke-WebRequest -UseBasicParsing -OutFile model\\rvm_mobilenetv3_fp32.onnx -Uri https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx

Speed on an i7-11800H: 11.6 fps at 768x432 (--ratio 0.6), 6.8 fps at 1280x720 (--ratio 0.375). A GPU
barely helps, because the blur and the encode run on the CPU anyway. Scale the take down first
(ffmpeg -vf scale=768:432) when the webcam is shown as a small inset, and try 20 s before the full take.
--ratio is RVM's downsample ratio (lower is faster, with softer edges); --blur is the Gaussian kernel
(25 is mild, 41 and up is heavy).
"""
import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

p = argparse.ArgumentParser()
p.add_argument("src")
p.add_argument("dst")
p.add_argument("--ffmpeg", default=os.environ.get("FFMPEG") or shutil.which("ffmpeg") or "ffmpeg")
p.add_argument("--model", default=str(Path(__file__).parent / "model" / "rvm_mobilenetv3_fp32.onnx"))
p.add_argument("--provider", default="cpu")
p.add_argument("--ratio", type=float, default=0.6)
p.add_argument("--blur", type=int, default=25)
a = p.parse_args()

providers = {
    "cpu": ["CPUExecutionProvider"],
    "dml": ["DmlExecutionProvider", "CPUExecutionProvider"],
    "cuda": ["CUDAExecutionProvider", "CPUExecutionProvider"],
}[a.provider]
sess = ort.InferenceSession(a.model, providers=providers)
print("providers in use:", sess.get_providers())

cap = cv2.VideoCapture(a.src)
w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS)
n_total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

enc = subprocess.Popen(
    [a.ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
     "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", f"{fps}", "-i", "-",
     "-i", a.src, "-map", "0:v", "-map", "1:a?",
     "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", a.dst],
    stdin=subprocess.PIPE)

state = [np.zeros((1, 1, 1, 1), np.float32) for _ in range(4)]
ratio = np.array([a.ratio], np.float32)
k = a.blur | 1
n = 0
t0 = time.perf_counter()
while True:
    ok, bgr = cap.read()
    if not ok:
        break
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    src = (rgb.astype(np.float32) / 255.0).transpose(2, 0, 1)[None]
    fgr, pha, *state = sess.run(None, {
        "src": src, "r1i": state[0], "r2i": state[1], "r3i": state[2], "r4i": state[3],
        "downsample_ratio": ratio})
    alpha = pha[0, 0][..., None]  # H W 1, 0..1
    bg = cv2.GaussianBlur(bgr, (k, k), 0)
    out = alpha * bgr + (1.0 - alpha) * bg
    enc.stdin.write(np.clip(out, 0, 255).astype(np.uint8).tobytes())
    n += 1
enc.stdin.close()
enc.wait()
dt = time.perf_counter() - t0
print(f"{n} frames of {n_total} in {dt:.2f}s = {n / dt:.1f} fps ({w}x{h}, ratio {a.ratio})")
sys.exit(enc.returncode)
