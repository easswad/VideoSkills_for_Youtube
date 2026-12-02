---
name: flux-wan-clips
description: Free AI video clips. FLUX.1-schnell draws the first frame and Wan 2.2 animates it, both on free Hugging Face Spaces. Then the clip is built like the OpenArt sample (9:16, 720p, 5 s, cinematic prompt, no text) and joined into a Short or B-roll.
---

# FLUX-WAN Clips: free AI video clips, prompt to finished Short

Two free open-source models on free Hugging Face hosting:
1. **FLUX.1-schnell** (Black Forest Labs, Apache-2.0) draws the first frame.
2. **Wan 2.2** image-to-video (Alibaba, Apache-2.0) animates that frame.

The clips are then finished to match the OpenArt reference sample: vertical 9:16, 720x1280, about 5 s, 30 fps, a cinematic prompt, and no text or logos in the picture. Several clips joined with 0.3 s dissolves make a Short or B-roll for a long video.

## Config (edit for another user or channel)
| Key | Value |
|---|---|
| Frame Space | `black-forest-labs/FLUX.1-schnell`, endpoint `/infer` |
| Animate Space | `Saravutw/WAN2.2_I2V_LIGHTNING_4-8step_custom`, endpoint `/generate_video` (fallbacks below) |
| HF token | `HF_TOKEN` env var, a free "read" token from huggingface.co/settings/tokens |
| Output spec | 720x1280, 30 fps, H.264 yuv420p, CRF 18, 5 s per clip |
| Channel / subscribe link | `https://www.youtube.com/@easswad` |
| Playlist (Shorts) | `#Shorts | For very short videos` |

## Standing rules
- **Free only.** Use the free Spaces. Don't spend OpenArt, vidIQ, Higgsfield or Kling credits without asking.
- **No text, no logos** in the generated picture. Every prompt ends with "No text, no logos."
- **Own work only.** Don't prompt for real people's likeness, brands or copyrighted characters.
- **Approvals:** show the shot list (prompts) before generating, and show the finished clip before any upload.
- **Credit line** in every description: `Made with FLUX.1-schnell (Black Forest Labs) and Wan 2.2 (Alibaba), Apache-2.0`.
- **Every upload:** after upload, read the video back and check that the title, tags and playlist were applied. List the exact tags and the playlists in the report.

## Where it runs
`gradio_client` calls the Spaces over HTTPS, so any machine that can reach huggingface.co works: your PC, a cloud sandbox, or the Composio remote workbench (use the workbench when huggingface.co is blocked where Claude runs).

```
pip install gradio_client pillow
export HF_TOKEN=hf_xxx      # strongly recommended, see "Quota" below
```
ffmpeg is needed for step 4.

### Quota
Both Spaces run on ZeroGPU. Anonymous calls share a tiny per-IP quota and fail with "You have exceeded your ZeroGPU runs limit" (seen on shared cloud IPs). A free HF account token gives a personal daily quota; HF PRO gives about 8x more. If a Space is busy or out of quota, wait, switch to a fallback Space, or duplicate the Space to your own account.

## Pipeline
### 1. Shot list
Write `shots.json` (see `templates/shots.json`): one entry per clip, each with a `frame_prompt` (still image) and a `motion_prompt` (what moves and how the camera moves). Build prompts with the OpenArt formula in `templates/prompt_formula.md`:

shot type → subject → action → setting → lighting → camera move → "smooth motion, vibrant saturated colors, shallow depth of field, high detail" → mood → "No text, no logos."

The frame prompt describes the still. The motion prompt only describes change (action plus camera move), since the frame already fixes the look.

### 2. First frames (FLUX.1-schnell)
```
python scripts/gen_frame.py shots.json out/        # writes out/01_frame.png, 02_frame.png ...
```
576x1024 (9:16, multiples of 64), 4 steps. Re-roll a bad frame with `--only 03 --seed 1234`. Check every frame before animating: hands, faces, stray text and logos.

### 3. Animate (Wan 2.2)
```
python scripts/animate.py shots.json out/          # writes out/01_raw.mp4 ...
python scripts/animate.py --list-api               # prints the Space's endpoints if a call fails
```
The default Space takes up to about 5 s per clip (`duration_seconds`). If the Space changes its API, run `--list-api` and pass `--space` / `--api-name`. Fallback Spaces (checked 2026-12-01): `prithivMLmods/Wan2.2-Fast` (takes `image_b64`, not a file), `Wan-AI/Wan2.2-S2V` (speech-to-video, not for this).

### 4. Finish like the OpenArt sample
```
bash scripts/finish_clip.sh out/01_raw.mp4 out/01.mp4        # 720x1280, 30 fps, 5 s, H.264
bash scripts/join_clips.sh final.mp4 out/0*.mp4              # 0.3 s dissolves between clips
```
`finish_clip.sh` scales and crops to 720x1280, interpolates to 30 fps, and pads the end by holding the last frame if the clip is short of 5 s (it trims if longer). Add music afterwards; the clips are silent.

### 5. Deliver / upload
Put the final file in the project files folder. For a Short, use the channel's upload path (see the 3DVID or 2DVID skill), with the credit line in the description.

## Known gotchas
- FLUX widths and heights must be multiples of 64 (576x1024 is the closest to 9:16).
- Wan lightning (4-8 step) Spaces are fast but drift on long clips. Keep each clip ≤ 5 s and keep motion simple: one subject action plus one camera move.
- Strong text in the frame prompt (signs, posters) makes FLUX draw letters. Leave it out.
- Space ids and endpoints change. `--list-api` shows the current signature.
