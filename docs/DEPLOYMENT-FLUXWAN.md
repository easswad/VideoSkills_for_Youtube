# FLUX-WAN Clips: setup guide

## 1. Install the skill
- **Claude app:** download `dist/FLUXWAN.zip` → **Settings → Capabilities → Skills → Upload skill**.
- **Claude Code:** `cp -r flux-wan-clips ~/.claude/skills/flux-wan-clips`

## 2. Pick where the scripts run
The scripts only need HTTPS access to huggingface.co. Options:
| Where | When to use |
|---|---|
| Your PC | Simplest. `pip install gradio_client pillow` and install ffmpeg. |
| Claude's cloud sandbox | Works if its network policy allows huggingface.co. |
| Composio remote workbench | When huggingface.co is blocked where Claude runs. Run `gen_frame.py` / `animate.py` logic there and download the files. |

## 3. Hugging Face token (free)
1. Create a free account at huggingface.co.
2. Settings → Access Tokens → **New token**, type **Read**.
3. `export HF_TOKEN=hf_...` (Windows: `setx HF_TOKEN hf_...`). Never commit the token.

Without a token, ZeroGPU Spaces fail fast with "You have exceeded your ZeroGPU runs limit", especially on shared cloud IPs.

## 4. Check the Spaces
```
python flux-wan-clips/scripts/animate.py --list-api
```
If the default Wan Space is gone or changed, pick another Wan 2.2 image-to-video Space on huggingface.co/spaces, then pass `--space <owner/name> --api-name <endpoint>`. Or click **Duplicate this Space** to run your own copy (needs a GPU you pay for, or ZeroGPU with HF PRO).

## 5. First run
```
cd flux-wan-clips
python scripts/gen_frame.py examples/fox-snow/shots.json out/
python scripts/animate.py   examples/fox-snow/shots.json out/
for i in 01 02 03; do bash scripts/finish_clip.sh out/${i}_raw.mp4 out/${i}.mp4; done
bash scripts/join_clips.sh out/fox.mp4 out/01.mp4 out/02.mp4 out/03.mp4
```
Expected: `out/fox.mp4`, 720x1280, 30 fps, about 14.4 s (3 × 5 s minus two 0.3 s dissolves), silent.
