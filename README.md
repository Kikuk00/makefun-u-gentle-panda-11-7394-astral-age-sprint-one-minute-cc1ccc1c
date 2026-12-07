# Astral Age Sprint: One Minute of Star Magic

[![Astral Age Sprint: One Minute of Star Magic](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/c/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/Kikuk00/makefun-u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/rank.svg)](https://make.fun/c/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![Reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/Kikuk00/makefun-u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/reward.svg)](https://make.fun/c/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 40-second vertical pilot (1080x1920, H.264 + AAC) for an 80s New Age space
magic fantasy series. A hooded traveller in a violet cloak, carrying a glowing
sigil staff, crosses a crystal bridge over a starfield void, cups a glowing
crystal orb, casts a spell of concentric sigil rings, passes a giant crystal
gateway, and rides a tunnel of neon stars and chrome ribbons — returning in
the finale before a radiant dawn nebula, staff raised, same silhouette as the
opening shot.

Everything is original: the 8 stills were generated fresh for this entry,
and the ambient synth-pad soundtrack was synthesised from scratch with
ffmpeg (layered sine chords, no borrowed music, samples or footage).

## Files

- `video.mp4` — the video: 40 s, 1080x1920, H.264 yuv420p, 30 fps, AAC stereo 44.1 kHz
- `keyframes.jpg` — the 8-still sheet (1004x886), extracted with the exact commands from RULES.txt
- `main.py` — stdlib-only entrypoint: copies `keyframes.jpg` to `$MAKEFUN_OUTPUT_DIR/entry.png`
- `build_video.py` — the program that made the video (ffmpeg assembly + synthesised audio)
- `BUILD_NOTES.md` — how the stills, video and audio were made

## Reproduce

```sh
python3 build_video.py source_stills/ .
# source_stills/ holds shot-1.png .. shot-8.png (the 8 generated stills)
```
