#!/usr/bin/env python3
"""Animate each FLUX frame with Wan 2.2 image-to-video on a free HF Space.

usage: animate.py shots.json OUTDIR [--only 03] [--space ID] [--api-name /generate_video]
       animate.py --list-api [--space ID]
"""
import argparse, json, os, shutil
from gradio_client import Client, handle_file

p = argparse.ArgumentParser()
p.add_argument("shots", nargs="?"); p.add_argument("outdir", nargs="?")
p.add_argument("--only")
p.add_argument("--space", default="Saravutw/WAN2.2_I2V_LIGHTNING_4-8step_custom")
p.add_argument("--api-name", default="/generate_video")
p.add_argument("--duration", type=float, default=5.0, help="seconds (Space may cap lower)")
p.add_argument("--steps", type=int, default=6)
p.add_argument("--list-api", action="store_true")
a = p.parse_args()

client = Client(a.space, hf_token=os.environ.get("HF_TOKEN"), verbose=False)
if a.list_api:
    client.view_api(); raise SystemExit

NEG = ("blurry, low quality, chaotic, deformed, watermark, text, logo, subtitles, "
       "bad anatomy, shaky camera, flicker")
shots = json.load(open(a.shots))["shots"]
for s in shots:
    if a.only and s["id"] != a.only:
        continue
    frame = os.path.join(a.outdir, f'{s["id"]}_frame.png')
    res = client.predict(
        input_image=handle_file(frame),
        last_image=None,  # required by the default Space; None = no end frame
        prompt=s["motion_prompt"],
        negative_prompt=NEG,
        steps=a.steps,
        duration_seconds=s.get("duration", a.duration),
        api_name=a.api_name)
    # Spaces return (video, seed) or {"video": path} depending on version
    v = res[0] if isinstance(res, (list, tuple)) else res
    v = v.get("video", v) if isinstance(v, dict) else v
    out = os.path.join(a.outdir, f'{s["id"]}_raw.mp4')
    shutil.copy(v, out)
    print(f'{s["id"]}: {out}')
