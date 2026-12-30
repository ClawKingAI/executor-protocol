# Executor Protocol illustrations

Both 20-second films use Remotion and Three.js to illustrate recorded local results. The workstation and scanning device are 3D illustrations. The data comes from the original six Qwen runs. The newer [three-model comparison](../evals/comparison/README.md) is separate.

| Film | What to look for | Source |
|---|---|---|
| [Count check](../media/count-check.mp4) | The host counts 13 letters. Both reports pass the initial text checks, but only the second count matches. The commands run in local terminals during preparation. | [Case xp-213](../evals/prompts.jsonl#L213), [Qwen3.5](../evals/runs/qwen3.5-9b.jsonl#L213) and [Qwen3-VL](../evals/runs/qwen3-vl-8b-instruct.jsonl#L213) |
| [Reply replay](../media/reply-replay.mp4) | Each light represents one recorded reply. Two sweeps check completion, wording and format, then compare the Result with an independent answer. | [Six original runs](../evals/runs) and [release decisions](../evals/gate-results.md) |

Count check has a quiet original [instrumental](audio/warm.m4a). Reply replay has no audio track. Both have on-screen captions. The root README includes looping GIFs and reduced-motion stills.

## Rebuild the artwork and films

Use a separate checkout on macOS or Linux with Node.js, npm, Python 3.10 or newer, FFmpeg with libx264, ffprobe and a WebGL 2 capable Chrome installation. Start in the repository root.

```sh
cd motion
npm ci
npm run render
```

[prepare.py](prepare.py) runs the [original replay](../evals/gate_replay.py) and checks its totals. [session.py](session.py) runs the two count checks and records the command, output, exit status and byte count. A changed fixture or unexpected decision stops the build. No model or API key is required.

The render command checks TypeScript and replaces the cover, MP4s, GIFs and stills in [media](../media). The six SVG icons are separate drawings. On macOS it uses Google Chrome from Applications when available. Set `REMOTION_BROWSER` to use a specific Chromium executable. Otherwise Remotion may download its own browser. Temporary files and the silent first film stay in the ignored `build/` directory.

## Edit the timing

Run these commands inside `motion/` to preview the visuals in Remotion Studio.

```sh
npm run prepare-data
npm run studio
```

Edit [count.json](count.json) or [replay.json](replay.json) in seconds. [render.py](render.py) adds the first film's soundtrack after rendering and checks the output streams. Review the audio length, camera timing, captions and poster frames when changing the timelines.

See the [Remotion license](https://www.remotion.dev/license). Fontsource supplies local copies of Manrope and IBM Plex Mono. The protocol and its CLI require none of the rendering dependencies.
