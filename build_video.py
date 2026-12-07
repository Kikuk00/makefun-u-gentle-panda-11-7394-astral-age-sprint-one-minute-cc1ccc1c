#!/usr/bin/env python3
"""Build video.mp4 + keyframes.jpg for 'Astral Age Sprint: One Minute of Star Magic'.

Usage (run on your own machine, ffmpeg/ffprobe required):
    python3 build_video.py [source_stills_dir] [output_dir]

source_stills_dir must hold shot-1.png .. shot-8.png (1080x1920-ish, 9:16),
the 8 original AI-generated stills. Each still becomes a 5 s Ken Burns
shot (slow pan/zoom via scale+crop), 8 x 5 s = 40 s total, 1080x1920,
H.264 yuv420p, 30 fps, crf 23.

The soundtrack is synthesised from scratch with ffmpeg only: four
layered sine/triangle pad chords (Am - F - C - G), slow tremolo and
crossfades, 40 s stereo 44.1 kHz AAC. No borrowed music, samples or footage.

keyframes.jpg is then extracted with exactly the commands from RULES.txt
(ffprobe duration, 8 stills at (i+0.5)*d/8, scale 248:441 pad, tile 4x2).
"""
import os
import subprocess
import sys

SHOTS = 8
SHOT_LEN = 5
FPS = 30
W, H = 1080, 1920

# Am - F - C - G pad chords (Hz)
CHORDS = [
    [110.00, 130.81, 164.81, 220.00, 329.63],
    [87.31, 110.00, 130.81, 174.61, 220.00],
    [130.81, 164.81, 196.00, 261.63, 329.63],
    [98.00, 123.47, 146.83, 196.00, 246.94],
]


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run(cmd, check=True, **kw)


def build(src_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    work = os.path.join(out_dir, "_work")
    os.makedirs(work, exist_ok=True)

    # --- 1. Normalise stills to 1080x1920 PNGs -------------------------
    stills = []
    for i in range(1, SHOTS + 1):
        src = os.path.join(src_dir, f"shot-{i}.png")
        dst = os.path.join(work, f"shot-{i}.png")
        run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf",
             f"scale={W}:{H}:force_original_aspect_ratio=increase,"
             f"crop={W}:{H}", dst])
        stills.append(dst)

    # --- 2. One 5 s Ken Burns segment per still ------------------------
    # Alternate pan directions so the sheet's shots each visibly play.
    segs = []
    for idx, still in enumerate(stills):
        seg = os.path.join(work, f"seg-{idx}.mp4")
        # crop window moves across the 1.2x overscan over 150 frames
        if idx % 4 == 0:
            x, y = "(in_w-out_w)*n/149", "(in_h-out_h)*n/149"
        elif idx % 4 == 1:
            x, y = "(in_w-out_w)*(1-n/149)", "(in_h-out_h)*n/149"
        elif idx % 4 == 2:
            x, y = "(in_w-out_w)*n/149", "(in_h-out_h)*(1-n/149)"
        else:
            x, y = "(in_w-out_w)*(1-n/149)", "(in_h-out_h)*(1-n/149)"
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", str(FPS),
             "-t", str(SHOT_LEN), "-i", still, "-vf",
             f"scale=1296:2304,crop={W}:{H}:x='{x}':y='{y}',format=yuv420p",
             "-r", str(FPS), "-c:v", "libx264", "-crf", "23",
             "-preset", "medium", "-an", seg])
        segs.append(seg)

    concat_list = os.path.join(work, "concat.txt")
    with open(concat_list, "w") as f:
        for s in segs:
            f.write(f"file '{os.path.abspath(s)}'\n")
    silent = os.path.join(work, "silent.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
         "-i", concat_list, "-c", "copy", silent])

    # --- 3. Original ambient synth-pad soundtrack (ffmpeg only) --------
    chord_files = []
    for ci, freqs in enumerate(CHORDS):
        wav = os.path.join(work, f"chord-{ci}.wav")
        inputs, filt = [], []
        for j, fq in enumerate(freqs):
            inputs += ["-f", "lavfi", "-i",
                       f"sine=frequency={fq}:sample_rate=44100:duration=11.5"]
        # a soft high shimmer tone on top of each chord
        inputs += ["-f", "lavfi", "-i",
                   "sine=frequency=880:sample_rate=44100:duration=11.5"]
        n = len(freqs) + 1
        parts = [f"[{j}:a]volume=0.14[a{j}]" for j in range(n)]
        mix = "".join(f"[a{j}]" for j in range(n))
        filt = (";".join(parts) + ";" + mix +
                f"amix=inputs={n}:normalize=0,"
                "tremolo=f=0.1:d=0.4,lowpass=f=2200,volume=0.5")
        run(["ffmpeg", "-v", "error", "-y", *inputs,
             "-filter_complex", filt, "-t", "11.5", wav])
        chord_files.append(wav)

    # Crossfade the four 11.5 s chords by 2 s -> exactly 40 s.
    audio = os.path.join(work, "audio.wav")
    af_inputs = []
    for c in chord_files:
        af_inputs += ["-i", c]
    fc = "[0][1]acrossfade=d=2:c1=tri:c2=tri[a01];" \
         "[a01][2]acrossfade=d=2:c1=tri:c2=tri[a02];" \
         "[a02][3]acrossfade=d=2:c1=tri:c2=tri[aout];" \
         "[aout]afade=t=out:st=36:d=4[aout2]"
    run(["ffmpeg", "-v", "error", "-y", *af_inputs, "-filter_complex", fc,
         "-map", "[aout2]", "-t", "40", audio])

    # --- 4. Mux video + audio ------------------------------------------
    video = os.path.join(out_dir, "video.mp4")
    run(["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", audio,
         "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
         "-t", "40", "-shortest", video])

    # --- 5. keyframes.jpg, exactly per RULES.txt ------------------------
    dur = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", video], check=True, capture_output=True,
        text=True).stdout.strip()
    d = float(dur)
    print("duration:", d, flush=True)
    for i in range(8):
        t = (i + 0.5) * d / 8
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video,
             "-frames:v", "1", "-vf",
             "scale=248:441:force_original_aspect_ratio=decrease,"
             "pad=248:441:(ow-iw)/2:(oh-ih)/2:black",
             os.path.join(work, f"still-{i}.png")])
    kf = os.path.join(out_dir, "keyframes.jpg")
    run(["ffmpeg", "-v", "error", "-y", "-i",
         os.path.join(work, "still-%d.png"),
         "-vf", "tile=4x2:padding=4:color=black",
         "-frames:v", "1", "-q:v", "3", kf])
    if os.path.getsize(kf) > 1048576:
        run(["ffmpeg", "-v", "error", "-y", "-i",
             os.path.join(work, "still-%d.png"),
             "-vf", "tile=4x2:padding=4:color=black",
             "-frames:v", "1", "-q:v", "8", kf])
    print("wrote", video, "and", kf, flush=True)


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "source_stills"
    out = sys.argv[2] if len(sys.argv) > 2 else "."
    build(src, out)
