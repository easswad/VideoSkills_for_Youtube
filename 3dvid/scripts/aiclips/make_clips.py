#!/usr/bin/env python3
"""AI clips mode for 3DVID: FLUX.1-schnell first frame -> Wan 2.2 image-to-video.

Free: both models run on public Hugging Face Spaces through gradio_client.
Run it on a machine that can reach huggingface.co (the render PC).

  pip install gradio_client pillow
  set HF_TOKEN=hf_...            (optional, your own free token: more ZeroGPU quota)

  python make_clips.py frames shots.txt out/          # step 1: first frames + contact sheet
  python make_clips.py animate shots.txt out/         # step 2: animate every frame
  python make_clips.py animate shots.txt out/ --only 3,7

shots.txt: one shot per line, "id | prompt | motion". Example:
  01 | Cinematic vertical shot of a tiny blue robot surfing a turquoise wave at golden sunset, warm backlight | camera tracks alongside, spray sparkles

Spaces change their APIs. The script reads each Space's view_api() and fills
parameters by name, so a renamed endpoint only needs --flux-space/--wan-space.
"""
import argparse, os, re, shutil, sys, time
from pathlib import Path

STYLE = ("smooth motion, vibrant saturated colors, shallow depth of field, "
         "high detail, calm uncluttered background. No text, no logos.")
NEG = "text, letters, watermark, logo, blurry, distorted face, extra limbs, jitter, flicker"


def client(space):
    from gradio_client import Client
    tok = os.environ.get("HF_TOKEN")
    return Client(space, hf_token=tok) if tok else Client(space)


def endpoints(c):
    api = c.view_api(return_format="dict", print_info=False)
    return api.get("named_endpoints", {})


def pick(eps, wanted):
    for w in wanted:
        if w in eps:
            return w
    return next(iter(eps))  # first named endpoint


def call(c, name, eps, values):
    """Pass values by parameter name; leave unknown params at their defaults."""
    params = eps[name].get("parameters", [])
    kw = {}
    for p in params:
        pname = p.get("parameter_name") or p.get("label", "")
        key = pname.lower()
        for k, v in values.items():
            if k in key:
                kw[pname] = v
                break
    for attempt in range(4):
        try:
            return c.predict(api_name=name, **kw)
        except Exception as e:  # queue full / quota: back off
            print(f"  retry {attempt+1}: {e}", file=sys.stderr)
            time.sleep(30 * (attempt + 1))
    raise SystemExit(f"Space call failed: {name}")


def first_path(res):
    if isinstance(res, (list, tuple)):
        res = res[0]
    if isinstance(res, dict):
        res = res.get("video") or res.get("path") or res.get("url")
    return res


def read_shots(path):
    shots = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        sid, prompt = parts[0], parts[1]
        if not re.fullmatch(r"\d{1,3}", sid):
            raise SystemExit(f"bad shot id {sid!r}: use digits only, e.g. 01")
        motion = parts[2] if len(parts) > 2 else "slow camera push-in"
        shots.append((sid, prompt, motion))
    return shots


def contact_sheet(files, out):
    from PIL import Image
    ims = [Image.open(f).convert("RGB").resize((240, 427)) for f in files]
    cols = min(6, len(ims)); rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 248 + 8, rows * 435 + 8), (20, 20, 20))
    for i, im in enumerate(ims):
        sheet.paste(im, (8 + (i % cols) * 248, 8 + (i // cols) * 435))
    sheet.save(out, quality=88)


def do_frames(a, shots, out):
    c = client(a.flux_space); eps = endpoints(c)
    name = pick(eps, ["/infer", "/generate", "/predict"])
    fdir = out / "frames"; fdir.mkdir(parents=True, exist_ok=True)
    done = []
    for sid, prompt, _ in shots:
        dst = fdir / f"shot{sid}.png"
        if dst.exists() and not a.force:
            done.append(dst); continue
        print(f"FLUX shot {sid}")
        res = call(c, name, eps, {"prompt": f"{prompt}, {STYLE}", "seed": a.seed,
                                  "randomize": False, "width": 720, "height": 1280,
                                  "step": 4})
        shutil.copy(first_path(res), dst); done.append(dst)
    contact_sheet(done, out / "frames_contact.jpg")
    print(f"Contact sheet: {out/'frames_contact.jpg'}  (show the user before animating)")


def do_animate(a, shots, out):
    from gradio_client import handle_file
    c = client(a.wan_space); eps = endpoints(c)
    name = pick(eps, ["/generate_video", "/generate", "/infer", "/predict"])
    cdir = out / "clips"; cdir.mkdir(parents=True, exist_ok=True)
    only = set(a.only.split(",")) if a.only else None
    for sid, prompt, motion in shots:
        if only and sid not in only and sid.lstrip("0") not in only:
            continue
        frame = out / "frames" / f"shot{sid}.png"
        dst = cdir / f"shot{sid}.mp4"
        if dst.exists() and not a.force:
            continue
        print(f"Wan 2.2 shot {sid}")
        res = call(c, name, eps, {"image": handle_file(str(frame)),
                                  "prompt": f"{prompt}, {motion}, {STYLE}",
                                  "negative": NEG, "duration": a.seconds,
                                  "seed": a.seed, "randomize": False, "step": a.steps})
        shutil.copy(first_path(res), dst)
    print(f"Clips in {cdir}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["frames", "animate"])
    ap.add_argument("shots"); ap.add_argument("out")
    ap.add_argument("--flux-space", default="black-forest-labs/FLUX.1-schnell")
    ap.add_argument("--wan-space", default="zerogpu-aoti/wan2-2-fp8da-aoti-faster")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--seconds", type=float, default=5.0)
    ap.add_argument("--steps", type=int, default=6)
    ap.add_argument("--only"); ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    shots = read_shots(a.shots); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    (do_frames if a.stage == "frames" else do_animate)(a, shots, out)


if __name__ == "__main__":
    main()
