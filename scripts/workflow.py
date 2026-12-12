"""Validate, render and verify a short, single-scene animated film."""
from __future__ import annotations
import argparse
import json
import math
import random
from pathlib import Path
import shutil
import subprocess
import sys
import wave

ROOT = Path(__file__).resolve().parents[1]
RATES = {12, 16, 24, 25, 30}
SHAPES = {"vertical": (540, 960), "wide": (960, 540)}
TONES = {"ping": (784, .16), "thud": (122, .22), "spark": (1046, .28), "rail": (71, .92),
         "latch": (240, .31), "step": (115, .13)}
SAMPLE_RATE = 24000


class PlanError(ValueError):
    """The timeline cannot be rendered without a correction."""


def time_value(value, end, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= end or not math.isfinite(value):
        raise PlanError(f"{label} must be seconds in [0, {end}]")
    return value


def load_plan(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("version") != 1 or isinstance(data.get("version"), bool):
        raise PlanError("expected a version 1 JSON object")
    fps, shape = data.get("fps"), data.get("format")
    if not isinstance(fps, int) or fps not in RATES or not isinstance(shape, str) or shape not in SHAPES:
        raise PlanError("unsupported format or FPS")
    end = time_value(data.get("duration"), 60, "duration")
    if end < 1 or not math.isclose(end * fps, round(end * fps), rel_tol=0, abs_tol=1e-7):
        raise PlanError("duration must be at least 1s and contain a whole number of frames")
    prior = 0
    for field in ("captions", "effects"):
        if not isinstance(data.get(field), list) or len(data[field]) > 250:
            raise PlanError(f"{field} must be a list with no more than 250 records")
        for row in data[field]:
            if not isinstance(row, dict):
                raise PlanError(f"each {field} record must be an object")
            if field == "captions":
                start = time_value(row.get("start"), end, "caption start")
                stop = time_value(row.get("end"), end, "caption end")
                value = row.get("text")
                if start < prior or stop - start < .25:
                    raise PlanError("captions must be in order, non-overlapping, and at least 0.25s")
                if not isinstance(value, str) or not value.strip() or len(value) > 100 or any(ord(c) < 32 for c in value):
                    raise PlanError("caption must be one line of 1 to 100 printable characters")
                prior = stop
            else:
                at = time_value(row.get("at"), end, "effect time")
                kind = row.get("kind")
                if not isinstance(kind, str) or kind not in TONES:
                    raise PlanError("unknown effect kind")
                if at + TONES[kind][1] > end + 1e-7:
                    raise PlanError("effect extends beyond the end of the timeline")
    return data


def clock(t):
    ms = round(t * 1000)
    sec, ms = divmod(ms, 1000)
    minute, sec = divmod(sec, 60)
    hour, minute = divmod(minute, 60)
    return f"{hour:02d}:{minute:02d}:{sec:02d},{ms:03d}"


def write_srt(captions, output):
    output.write_text("".join(f"{i}\n{clock(r['start'])} --> {clock(r['end'])}\n{r['text']}\n\n"
                              for i, r in enumerate(captions, 1)), encoding="utf-8")


def write_effects(effects, duration, output):
    import array
    mix = [0.0] * round(SAMPLE_RATE * duration)
    for index, e in enumerate(effects):
        kind = e["kind"]
        rng = random.Random(index+15)
        hz, seconds = TONES[kind]
        start = round(SAMPLE_RATE * e["at"])
        for i in range(min(round(SAMPLE_RATE * seconds), len(mix) - start)):
            t = i / SAMPLE_RATE
            envelope = min(1., t / .008) * math.exp(-t * 16) * min(1., (seconds - t) / .024)
            tone = math.sin(2 * math.pi * hz * t)
            if kind == "rail":
                envelope = min(1., t/.08) * min(1., (seconds-t)/.22)
                sound = .12 * envelope * (.54*tone + .14*math.sin(6*math.pi*hz*t) + .3*rng.uniform(-1,1))
            elif kind in ("step", "latch"):
                impulse = envelope + (max(0., 1.-(t-.062)*28)*.26 if .062 < t < .096 else 0.)
                sound = .22 * impulse * (.56*tone + .44*rng.uniform(-1,1))
            else:
                sound = .24 * envelope * (tone + .24 * math.sin(4 * math.pi * hz * t))
            mix[start + i] += sound
    data = array.array("h", (round(32767 * min(.8, max(-.8, x))) for x in mix))
    if sys.byteorder != "little":
        data.byteswap()
    with wave.open(str(output), "wb") as w:
        w.setparams((1, 2, SAMPLE_RATE, 0, "NONE", "not compressed"))
        w.writeframes(data.tobytes())


def run(args, cwd=None, capture=False):
    return subprocess.run(args, cwd=cwd, check=True, text=True, capture_output=capture, timeout=900)


def render(plan, dest, scene, voice=None, music=None):
    for command in ("blender", "ffmpeg", "ffprobe"):
        if not shutil.which(command):
            raise PlanError(f"missing executable: {command}")
    for p in (scene, voice, music):
        if p is not None and not p.is_file():
            raise PlanError(f"input file not found: {p}")
    if dest.exists() and (not dest.is_dir() or any(dest.iterdir())):
        raise PlanError("render needs a new or empty output directory")
    dest.mkdir(parents=True, exist_ok=True)
    frames = dest / "frames"
    frames.mkdir()
    width, height = SHAPES[plan["format"]]
    fps, duration = plan["fps"], plan["duration"]
    write_srt(plan["captions"], dest / "captions.srt")
    write_effects(plan["effects"], duration, dest / "foley.wav")
    run(["blender", "-b", "--factory-startup", "--disable-autoexec", "-t", "6", "-P", str(scene), "--", str(frames), str(fps), str(round(fps*duration)), str(width), str(height)], cwd=dest)
    sequence = sorted(frames.glob("*.png"))
    if [x.name for x in sequence] != [f"{n:04d}.png" for n in range(1, round(fps*duration)+1)]:
        raise PlanError("rendered frame sequence is incomplete or misnumbered")
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-v", "error", "-framerate", str(fps), "-i", "frames/%04d.png", "-i", "foley.wav"]
    filters = ["[1:a]aresample=48000[a0]"]
    tracks = ["[a0]"]
    nn = 2
    for name, path, gain in (("voice", voice, 1), ("music", music, .22)):
        if path is not None:
            cmd += ["-i", str(path)]
            suffix = "[split]" if name=="voice" and music is not None else f"[{name}]"
            filters.append(f"[{nn}:a]aresample=48000,aformat=channel_layouts=mono,atrim=duration={duration},volume={gain},apad=whole_dur={duration}{suffix}")
            if name=="voice" and music is not None:
                filters.append("[split]asplit=2[voice][duck]")
            tracks.append(f"[{name}]" if name != "music" or voice is None else "[ducked]")
            if name=="music" and voice is not None:
                filters.append("[music][duck]sidechaincompress=threshold=.035:ratio=5:attack=15:release=210[ducked]")
            nn += 1
    filters.append("".join(tracks)+f"amix=inputs={len(tracks)}:normalize=0,alimiter=limit=.75[audio]")
    video = "format=yuv420p"
    if plan["captions"]:
        video = "subtitles=captions.srt:force_style='FontSize=18,Outline=2,MarginV=44'," + video
    filters.append(f"[0:v]{video}[video]")
    cmd += ["-filter_complex_threads", "2", "-filter_complex", ";".join(filters), "-map", "[video]", "-map", "[audio]",
            "-t", str(duration), "-c:v", "libx264", "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-movflags", "+faststart", "film.mp4"]
    run(cmd, cwd=dest)
    run(["ffmpeg", "-nostdin", "-v", "error", "-i", "film.mp4", "-f", "null", "-"], cwd=dest)
    meta = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", "film.mp4"], cwd=dest, capture=True).stdout)
    video_stream = next(s for s in meta["streams"] if s["codec_type"]=="video")
    audio_stream = next(s for s in meta["streams"] if s["codec_type"]=="audio")
    if (video_stream["width"], video_stream["height"]) != (width,height) or abs(float(meta["format"]["duration"])-duration) > .12:
        raise PlanError("encoded video dimensions or duration differ from the plan")
    result = {"duration":float(meta["format"]["duration"]), "width":width, "height":height, "frames":len(sequence),
              "video":video_stream["codec_name"], "audio":audio_stream["codec_name"], "fully_decoded":True}
    (dest / "qa.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("action", choices=["check", "render"])
    ap.add_argument("plan", type=Path)
    ap.add_argument("--out", type=Path, default=Path("build"))
    ap.add_argument("--scene", type=Path, help="Only pass a Blender Python script you reviewed and trust.")
    ap.add_argument("--voice", type=Path, help="Optional local narration authorized for the project.")
    ap.add_argument("--music", type=Path, help="Optional local music authorized for the project.")
    args = ap.parse_args()
    try:
        plan = load_plan(args.plan)
        if args.action == "check":
            print(f"Valid plan: {plan['duration']}s, {plan['fps']}fps, {plan['format']}")
        else:
            scene = args.scene or ROOT / "examples/lantern/scene.py"
            render(plan, args.out.resolve(), scene.resolve(), *(p.resolve() if p else None for p in (args.voice,args.music)))
    except (PlanError, OSError, subprocess.SubprocessError, json.JSONDecodeError) as exc:
        ap.exit(2, f"workflow: {exc}\n")


if __name__ == "__main__":
    main()
