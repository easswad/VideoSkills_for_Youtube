# OpenArt sample prompt formula

Reference: the user's OpenArt "Personal Project" sample, Vivix W1 text-to-video, 9:16, 720p, 5 s.
Every prompt follows this order, as one flowing sentence or comma list:

| # | Part | Example |
|---|---|---|
| 1 | Shot type | Cinematic medium close-up / wide establishing shot / low-angle hero shot |
| 2 | Subject | a red fox with frost on its fur |
| 3 | Action | turns its head slowly toward the camera |
| 4 | Setting | in a snowy pine forest |
| 5 | Lighting | at golden hour, warm rim light, soft haze |
| 6 | Camera move | slow dolly-in / gentle orbit left / crane up |
| 7 | Quality block | smooth motion, vibrant saturated colors, shallow depth of field, high detail |
| 8 | Mood | calm and magical |
| 9 | Closer | No text, no logos. |

Split it for this pipeline:
- **frame_prompt** (FLUX): parts 1, 2, 4, 5, 7 (without "smooth motion"), 8, 9. A still: no verbs of motion.
- **motion_prompt** (Wan): parts 3, 6, "smooth motion, shallow depth of field", 9. Only what changes.

Keep one subject action and one camera move per 5 s clip.
