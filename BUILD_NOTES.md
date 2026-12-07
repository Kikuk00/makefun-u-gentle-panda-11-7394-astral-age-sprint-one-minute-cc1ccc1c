# Build notes — Astral Age Sprint: One Minute of Star Magic

## Stills (8, all original, 1152x2048 / 9:16)
Generated fresh with the media image-generation tools, one prompt per shot,
all in the same style: 1980s New Age space magic fantasy, airbrushed poster
art — violet/pink nebulae, chrome geometry, glowing golden sigils, crystals.
The lead character is an original hooded traveller: deep-violet hooded cloak,
face hidden in shadow, tall staff topped with a glowing golden sigil.
Shot 1 (opening hook) and shot 8 (finale) mirror each other: traveller on a
chrome ridge, staff raised — violet nebula in shot 1, radiant golden dawn
nebula in shot 8. No text, no watermarks, no real people, no borrowed art.
Each still was inspected; none was weak, blank or glitched, so none was
regenerated. The source stills are not committed (only the video and sheet).

## Video (build_video.py, ffmpeg 8.1.2)
Each still was normalised to 1080x1920, then turned into a 5 s shot with a
slow Ken Burns pan/zoom (scale to 1296x2304, crop 1080x1920 moving across the
overscan, alternating directions), so every keyframe is a frame of a shot
that plays. 8 shots x 5 s = 40 s total. Segments concatenated, encoded
libx264, yuv420p, 30 fps, crf 23. Result: 1080x1920, 40.0 s, ~5.0 MB.

## Audio (ffmpeg only, no samples)
Four original pad chords (Am – F – C – G), each 5 sine tones + an 880 Hz
shimmer, mixed with tremolo (0.1 Hz) and a 2200 Hz lowpass, crossfaded 2 s
between chords (4 x 11.5 s - 3 x 2 s = 40 s), 4 s fade-out at the end.
Encoded AAC stereo 44.1 kHz, 128 kbps. Verified present with ffprobe.

## keyframes.jpg
Extracted with exactly the RULES.txt commands (ffprobe duration, 8 stills
at (i+0.5)*d/8, scale 248:441 + pad, tile 4x2, -q:v 3): 1004x886 px,
~390 KB (under the 1 MiB gate). The sheet was visually inspected: all 8
tiles are vivid, distinct and on-theme, none blank or black.

## Entry point
`main.py` (stdlib only) copies `keyframes.jpg` to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`) and prints the path.
Tested with a temp output dir; entry.png matches keyframes.jpg byte for byte.
