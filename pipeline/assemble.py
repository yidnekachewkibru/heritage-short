"""Stage: assembly. Builds the radio cut or the finished film in both aspect ratios, all from the storyboard.

  python pipeline/assemble.py radio   -> outputs/final/radio_cut.mp4
  python pipeline/assemble.py film    -> outputs/final/film_16x9.mp4 and film_9x16.mp4
  python pipeline/assemble.py radio voice_only | no_duck   -> test variants (see VARIANTS)
"""
import json
import sys
import textwrap
import time

from common import OUT, ROOT, duration, load_storyboard, log_call, read_manifest, run

STAGE = "assemble"
FINAL = OUT / "final"
BUILD = OUT / "build"
LEAD = 0.3  # seconds of picture before the voice starts in each shot


def timeline(sb, narr):
    """Shot start/end times. The narration sets the length of each shot."""
    t, rows = 0.0, []
    pause = sb["voice"].get("pause_after_s", 0.6)
    for s in sb["shots"]:
        n = narr[s["id"]]["duration_s"]
        d = round(max(s.get("min_duration_s", 6.0), n + LEAD + pause), 3)
        rows.append({"id": s["id"], "start": round(t, 3), "dur": d, "narr": n, "wav": narr[s["id"]]["file"],
                     "sub": s["narration"]["subtitle_en"], "lufs": narr[s["id"]].get("lufs")})
        t += d
    return rows, round(t, 3)


def ts(sec):
    h, m = int(sec // 3600), int(sec % 3600 // 60)
    return f"{h}:{m:02d}:{sec % 60:05.2f}"


def write_ass(path, rows, total, sb, w, h, font, margin_v, wrap, with_end_card=True):
    """Subtitles and end card as one ASS file sized to the output frame."""
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: Sub,DejaVu Sans,{font},&H00FFFFFF,&H00000000,&H80000000,0,1,3,1,2,40,40,{margin_v}
Style: Card,DejaVu Sans,{int(font * 0.9)},&H00FFFFFF,&H00000000,&H00000000,0,1,0,0,5,60,60,0
Style: CardTitle,DejaVu Sans,{int(font * 1.8)},&H00FFFFFF,&H00000000,&H00000000,1,1,0,0,5,60,60,0

[Events]
Format: Layer, Start, End, Style, Text
"""
    ev = []
    for r in rows:
        text = "\\N".join(textwrap.wrap(r["sub"], wrap)[:2])
        ev.append(f"Dialogue: 0,{ts(r['start'] + LEAD)},{ts(r['start'] + LEAD + r['narr'] + 0.3)},Sub,{text}")
    if with_end_card:
        lines = sb["end_card"]["lines"]
        body = "\\N".join("\\N".join(textwrap.wrap(x, wrap)) for x in lines[1:])
        card = f"{{\\rCardTitle}}{lines[0]}\\N\\N{{\\rCard}}{body}"
        ev.append(f"Dialogue: 0,{ts(total)},{ts(total + sb['end_card']['duration_s'])},Card,{card}")
    path.write_text(head + "\n".join(ev) + "\n", encoding="utf-8")


MIX_DEFAULTS = {"voice_lufs": -16, "music_lufs": -22, "voice_fade_ms": 30, "voice_fade_out_ms": 150,
                "room_tone_lufs": -45, "duck": True, "duck_threshold": 0.03, "duck_ratio": 3,
                "duck_attack_ms": 400, "duck_release_ms": 1200, "steady_music_lufs": -25}

# Mix variants, used to find the cause of an audio problem (EXPERIMENTS.md):
#   normal     music ducked under the voice (or steady if storyboard mix.duck is false)
#   voice_only no music at all
#   no_duck    music held at a steady low level, no ducking
VARIANTS = ("normal", "voice_only", "no_duck")


def mix_audio(sb, rows, total, music_file, out, variant="normal"):
    """Each line levelled to the same loudness with short fades, placed on the timeline; the
    music sits low and is gently ducked under the voice; then two-pass loudness normalisation."""
    mx = {**MIX_DEFAULTS, **sb.get("mix", {})}
    end = total + sb["end_card"]["duration_s"]
    fade = mx["voice_fade_ms"] / 1000
    fade_out = mx["voice_fade_out_ms"] / 1000
    cmd, parts = ["ffmpeg", "-y"], []
    for i, r in enumerate(rows):
        cmd += ["-i", ROOT / r["wav"]]
        gain = max(-20.0, min(20.0, mx["voice_lufs"] - r["lufs"])) if r.get("lufs") is not None else 0.0
        parts.append(f"[{i}:a]aresample=48000,volume={gain:.2f}dB,afade=t=in:d={fade},"
                     f"afade=t=out:st={max(r['narr'] - fade_out, 0):.3f}:d={fade_out},"
                     f"adelay={int((r['start'] + LEAD) * 1000)}:all=1[v{i}]")
    m = len(rows)
    voices = "".join(f"[v{i}]" for i in range(m))
    ducking = variant == "normal" and mx["duck"]
    if variant == "voice_only":
        parts.append(f"{voices}amix=inputs={m}:normalize=0:duration=longest,apad=whole_dur={end}[mix]")
    else:
        cmd += ["-stream_loop", "-1", "-i", ROOT / music_file]
        level = mx["music_lufs"] if ducking else mx["steady_music_lufs"]
        parts.append(f"{voices}amix=inputs={m}:normalize=0:duration=longest,apad=whole_dur={end}"
                     + (",asplit=2[vo][sc]" if ducking else "[vo]"))
        parts.append(f"[{m}:a]aresample=48000,atrim=0:{end},loudnorm=I={level}:TP=-3:LRA=7,aresample=48000,"
                     f"afade=t=in:d=1.5,afade=t=out:st={end - 2.5}:d=2.5[mu]")
        if ducking:
            parts.append(f"[mu][sc]sidechaincompress=threshold={mx['duck_threshold']}:ratio={mx['duck_ratio']}:"
                         f"attack={mx['duck_attack_ms']}:release={mx['duck_release_ms']}[bed]")
        else:
            parts.append("[mu]anull[bed]")
        # Room tone fills the gaps between lines so the track never drops to digital silence,
        # which testers heard as "a radio signal cutting out" (EXPERIMENTS 4c).
        parts.append(f"anoisesrc=d={end}:c=brown:r=48000:a=0.1,highpass=f=60,lowpass=f=900,"
                     f"loudnorm=I={mx['room_tone_lufs']}:TP=-9:LRA=5,aresample=48000,"
                     f"afade=t=in:d=1,afade=t=out:st={end - 2}:d=2[rt]")
        parts.append("[vo][bed][rt]amix=inputs=3:normalize=0:duration=first[mix]")
    pre = BUILD / "mix_pre.wav"
    run(cmd + ["-filter_complex", ";".join(parts), "-map", "[mix]", "-t", end, "-ar", "48000", "-ac", "2", pre])
    target, tp = sb["export"]["loudness_lufs"], sb["export"]["true_peak_db"]
    p = run(["ffmpeg", "-hide_banner", "-i", pre, "-af", f"loudnorm=I={target}:TP={tp}:LRA=11:print_format=json", "-f", "null", "-"])
    meas = json.loads(p.stderr[p.stderr.rindex("{"):p.stderr.rindex("}") + 1])
    af = (f"loudnorm=I={target}:TP={tp}:LRA=11:measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:"
          f"measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}:linear=true")
    run(["ffmpeg", "-y", "-i", pre, "-af", af, "-ar", "48000", "-ac", "2", out])
    return {"measured_input_lufs": float(meas["input_i"]), "measured_input_true_peak": float(meas["input_tp"]),
            "target_lufs": target, "target_true_peak": tp}


def export(square, audio, ass_name, w, h, y_shift, out):
    """Square master over a blurred fill of itself, with burned-in subtitles and end card."""
    fc = (f"[0:v]split=2[a][b];[a]scale={w // 4}:{h // 4}:force_original_aspect_ratio=increase,crop={w // 4}:{h // 4},"
          f"boxblur=10:3,scale={w}:{h},eq=brightness=-0.12[bg];[b]scale=1080:1080[fg];"
          f"[bg][fg]overlay=(W-w)/2:(H-h)/2{y_shift},ass={ass_name}:fontsdir=../../assets/fonts[v]")
    run(["ffmpeg", "-y", "-i", square, "-i", audio, "-filter_complex", fc, "-map", "[v]", "-map", "1:a",
         "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "24",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], cwd=BUILD)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "film"
    variant = sys.argv[2] if len(sys.argv) > 2 else "normal"
    if variant not in VARIANTS:
        sys.exit(f"unknown variant {variant}; use one of {VARIANTS}")
    suffix = "" if variant == "normal" else f"_{variant}"
    sb = load_storyboard()
    narr, music = read_manifest("narration"), read_manifest("music")
    FINAL.mkdir(parents=True, exist_ok=True)
    BUILD.mkdir(parents=True, exist_ok=True)
    rows, total = timeline(sb, narr)
    end = round(total + sb["end_card"]["duration_s"], 2)
    t0 = time.time()
    audio = BUILD / "mix.wav"
    loud = mix_audio(sb, rows, total, music["file"], audio, variant)
    fps = sb["export"]["fps"]

    if mode == "radio":
        write_ass(BUILD / "radio.ass", rows, total, sb, 1280, 720, 40, 60, 42, with_end_card=False)
        out = FINAL / f"radio_cut{suffix}.mp4"
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=black:s=1280x720:r={fps}:d={end}", "-i", audio,
             "-vf", "ass=radio.ass:fontsdir=../../assets/fonts", "-c:v", "libx264", "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac",
             "-b:a", "192k", "-shortest", out], cwd=BUILD)
        outs = [out]
    else:
        shots = read_manifest("shots")
        missing = [r["id"] for r in rows if r["id"] not in shots]
        if missing:
            sys.exit(f"no picture for {missing}. Run the shots stage first.")
        card = BUILD / "endcard.mp4"
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=black:s=1080x1080:r={fps}:d={sb['end_card']['duration_s']}",
             "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", card])
        lst = BUILD / "concat.txt"
        lst.write_text("".join(f"file '{(ROOT / shots[r['id']]['file']).as_posix()}'\n" for r in rows) + f"file '{card.as_posix()}'\n", encoding="utf-8")
        square = BUILD / "square.mp4"
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-crf", "18",
             "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", fps, square])
        write_ass(BUILD / "h.ass", rows, total, sb, 1920, 1080, 50, 60, 42)
        write_ass(BUILD / "v.ass", rows, total, sb, 1080, 1920, 44, 390, 40)
        outs = [FINAL / f"film_16x9{suffix}.mp4", FINAL / f"film_9x16{suffix}.mp4"]
        export(square, audio, "h.ass", 1920, 1080, "", outs[0])
        export(square, audio, "v.ass", 1080, 1920, "-140", outs[1])

    lengths = {o.name: round(duration(o), 2) for o in outs}
    log_call(STAGE, mode, "ffmpeg", "ffmpeg", {"mode": mode, "variant": variant, "shots": len(rows), "music": music["source"],
                                               "mix": {**MIX_DEFAULTS, **sb.get("mix", {})}}, "ok",
             latency_s=time.time() - t0, output=outs[0], extra={"durations_s": lengths, "loudness": loud})
    for name, secs in lengths.items():
        print(f"{name}: {secs}s")
    print(f"loudness before normalisation: {loud['measured_input_lufs']} LUFS -> target {loud['target_lufs']} LUFS")
    if mode == "film" and not 60 <= end <= 90:
        sys.exit(f"FILM LENGTH {end}s is outside 60-90s. Shorten narration lines or pause_after_s in storyboard.json.")


if __name__ == "__main__":
    main()
