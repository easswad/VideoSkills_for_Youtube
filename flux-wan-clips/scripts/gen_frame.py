#!/usr/bin/env python3
"""Draw the first frame of each shot with FLUX.1-schnell on a free HF Space.

usage: gen_frame.py shots.json OUTDIR [--only 03] [--seed N] [--space ID]
"""
import argparse, json, os, shutil
from gradio_client import Client
from PIL import Image

p = argparse.ArgumentParser()
p.add_argument("shots"); p.add_argument("outdir")
p.add_argument("--only", help="shot id to (re)generate, e.g. 03")
p.add_argument("--seed", type=int, help="fixed seed (default: random)")
p.add_argument("--space", default="black-forest-labs/FLUX.1-schnell")
p.add_argument("--width", type=int, default=576)
p.add_argument("--height", type=int, default=1024)
p.add_argument("--steps", type=int, default=4)
a = p.parse_args()

shots = json.load(open(a.shots))["shots"]
os.makedirs(a.outdir, exist_ok=True)
client = Client(a.space, hf_token=os.environ.get("HF_TOKEN"), verbose=False)
for s in shots:
    if a.only and s["id"] != a.only:
        continue
    img, seed = client.predict(
        s["frame_prompt"], a.seed or 0, a.seed is None,
        a.width, a.height, a.steps, api_name="/infer")
    out = os.path.join(a.outdir, f'{s["id"]}_frame.png')
    Image.open(img).convert("RGB").save(out)
    print(f'{s["id"]}: {out} (seed {seed})')
