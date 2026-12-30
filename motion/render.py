"""Render the local replays. Only Count has a soundtrack."""
import json
import os
from pathlib import Path
import subprocess
import sys

from prepare import HERE, prepare

MEDIA = HERE.parent / "media"
BUNDLE = "build/bundle"
BROWSER = os.getenv("REMOTION_BROWSER")
MAC_CHROME = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
if not BROWSER and sys.platform == "darwin" and MAC_CHROME.is_file():
    BROWSER = str(MAC_CHROME)
OPTIONS = ["--log=error", "--gl=angle"] + ([f"--browser-executable={BROWSER}"] if BROWSER else [])


def run(*args):
    subprocess.run(args, cwd=HERE, check=True)


def tiled_frames(pattern, count):
    """Catch Chrome screenshots that repeat a small tile across both axes."""
    width, height = 480, 270
    points = [y * width + x for y in range(5, height // 2, 13) for x in range(5, width // 2, 19)]
    command = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(pattern),
               "-frames:v", str(count), "-vf", f"scale={width}:{height}:flags=area,format=gray",
               "-f", "rawvideo", "-"]
    bad = []
    with subprocess.Popen(command, stdout=subprocess.PIPE) as process:
        for index in range(count):
            frame = process.stdout.read(width * height)
            if len(frame) != width * height:
                raise ValueError(f"Missing frame {index}")
            mean = sum(frame[p] for p in points) / len(points)
            contrast = sum(abs(frame[p] - mean) for p in points)
            if contrast < 6 * len(points):
                continue

            def repeats(step, size):
                return any(sum(abs(frame[p] - frame[p + step * d]) for p in points) < .18 * contrast
                           for d in range(size // 8, size // 2 + 1))

            if repeats(width, height) and repeats(1, width):
                bad.append(index)
    if process.returncode:
        raise ValueError("Frame decoding failed")
    return bad


def encode_frames(name_id, spec, silent):
    count = spec["fps"] * spec["duration"]
    folder = HERE / "build" / (name_id + "-frames")
    pattern = str(folder / ("element-%0" + str(len(str(count - 1))) + "d.jpeg"))
    for attempt in range(3):
        bad = tiled_frames(pattern, count)
        if not bad:
            break
        if attempt == 2:
            raise ValueError(f"Repeated image tiles on frames {bad}")
        for index in bad:
            print(f"Rendering {name_id} frame {index} again", flush=True)
            run("npx", "remotion", "still", BUNDLE, name_id, pattern % index,
                f"--frame={index}", "--overwrite", "--jpeg-quality=94", *OPTIONS)
    run("ffmpeg", "-v", "error", "-y", "-framerate", str(spec["fps"]), "-i", pattern,
        "-frames:v", str(count), "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-crf", "21", "-movflags", "+faststart", silent)


def render_film(name, target, poster):
    name_id = name.capitalize()
    folder = HERE / "build" / (name_id + "-frames")
    run("npx", "remotion", "render", BUNDLE, name_id, folder, "--sequence", "--overwrite",
        "--image-format=jpeg", "--concurrency=2", "--jpeg-quality=94", *OPTIONS)
    finish_film(name, target, poster)


def finish_film(name, target, poster):
    spec = json.loads((HERE / f"{name}.json").read_text(encoding="utf-8"))
    silent = f"build/{name.capitalize()}-silent.mp4"
    video = HERE / f"build/{target}.mp4"
    encode_frames(name.capitalize(), spec, silent)
    tracks = ["-i", "audio/warm.m4a", "-map", "0:v", "-map", "1:a"] if name == "count" else ["-map", "0:v", "-an"]
    run("ffmpeg", "-v", "error", "-y", "-i", silent, *tracks, "-c", "copy", "-movflags", "+faststart", video)
    streams = json.loads(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-of", "json", video]))["streams"]
    picture = streams[0]
    if ([s["codec_name"] for s in streams] != (["h264", "aac"] if name == "count" else ["h264"])
            or (picture["width"], picture["height"]) != (1920, 1080)
            or int(picture["nb_frames"]) != spec["fps"] * spec["duration"]
            or any(abs(float(s["duration"]) - spec["duration"]) > .05 for s in streams)):
        raise ValueError(f"Unexpected output for {name}")
    run("ffmpeg", "-v", "error", "-xerror", "-i", video, "-f", "null", "-")
    run("ffmpeg", "-v", "error", "-y", "-ss", str(poster/spec["fps"]), "-i", video,
        "-vf", "scale=960:-2:flags=lanczos", "-frames:v", "1", video.with_suffix(".png"))
    fps, width = (8, 640) if name == "count" else (6, 576)
    run("ffmpeg", "-v", "error", "-y", "-i", video, "-vf",
        f"fps={fps},scale={width}:-2:flags=lanczos,hqdn3d=4:4:5:5,split[a][b];"
        "[a]palettegen=max_colors=80:stats_mode=full[p];"
        "[b][p]paletteuse=dither=none:diff_mode=rectangle",
        "-loop", "0", video.with_suffix(".gif"))
    for ext in (".mp4", ".png", ".gif"):
        video.with_suffix(ext).replace(MEDIA / (target + ext))


if __name__ == "__main__":
    MEDIA.mkdir(exist_ok=True)
    prepare()
    run("npm", "run", "typecheck")
    run("npx", "remotion", "bundle", "src/index.tsx", f"--out-dir={BUNDLE}", "--log=error")
    run("npx", "remotion", "still", BUNDLE, "Cover", MEDIA / "cover.png", "--overwrite", *OPTIONS)
    render_film("count", "count-check", 264)
    render_film("replay", "reply-replay", 560)
