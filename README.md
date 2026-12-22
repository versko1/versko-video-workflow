# Versko Video Workflow

Project led by [Shauryalok Upadhyay](https://github.com/versko1).

A short film should survive with the sound off, and still make sense when you only hear it. This repository gives a coding agent a repeatable way to get there: script, timed storyboard, animated scenes, sound, captions, and a release check.

**Watch it:** [The Last Train](examples/last-train/film.mp4) is a ten-second retro 3D short with three shots, an articulated porter, a moving train and original rail, door and footstep effects. [See the shot breakdown](examples/last-train/README.md).

![Action frames from The Last Train](examples/last-train/preview.jpg)

**Run the smoke test:** render an eight-second low-poly lighthouse scene. Its wave edges move, the camera tracks, a visitor rises, and four procedural sound effects hit the timeline. The example includes captions and does not need a voice account or downloadable assets.

## Run the example locally

Install Python 3.10+, Blender (tested on 4.3), and FFmpeg with `ffprobe`, `libx264`, and subtitle support (`libass`). Ensure their commands are available on your PATH. Start in a local clone of this public repository:

```sh
python3 scripts/workflow.py check examples/lantern/plan.json
python3 scripts/workflow.py render examples/lantern/plan.json --out build/lantern
python3 -m unittest discover -s tests -v
```

Open `build/lantern/film.mp4`. The folder also holds editable SRT captions, Foley WAV, PNG frames, and `qa.json`. Use a fresh output folder for each render.

## Install the skill

From a clone of this repo, run the installer for the agent you're using. Replace `/path/to/your-project` with an existing local project directory:

```sh
python3 scripts/install_skill.py codex --project /path/to/your-project
# or:
python3 scripts/install_skill.py claude --project /path/to/your-project
```


After a successful install, look for `SKILL.md` in `.agents/skills/versko-video-workflow/` for Codex or `.claude/skills/versko-video-workflow/` for Claude Code. Both paths are relative to the directory passed to `--project`. If the skill directory already exists, the installer exits and preserves the files there.

The installer only copies the skill, guides, and local render scripts, under [Codex’s project skills directory](https://developers.openai.com/api/reference/cli) or [Claude Code’s project skills directory](https://code.claude.com/docs/en/skills). It does not install Blender or FFmpeg, enable hooks, or send data. Start a new agent session in that project and ask for `$versko-video-workflow` in Codex or `/versko-video-workflow` in Claude Code.

## Use it with an agent

Point your coding agent to [the skill](skills/versko-video-workflow/SKILL.md), then give it a brief with length, aspect, audience, and a visual idea. For example:

> Make a 12-second vertical stop-motion-style short about an umbrella that only opens indoors. Show the impossible action in the first second. Make the rain out of paper, and end on the same doorway. Keep it local; no uploads.

The skill guides the agent to design and implement the animation. The included renderer doesn't generate a scene from text: it validates a timeline, runs a reviewed Blender scene, and builds the deliverable. A wide frame is supported, but the bundled composition was designed for vertical.

To use your own reviewed scene and authorized voice or music files:

```sh
python3 scripts/workflow.py render my-plan.json --scene my-reviewed-scene.py \
  --voice narration.wav --music score.wav --out build/my-film
```

Voice and music are optional local files. With both present, the mix ducks music under speech. Prepare exact timing and word cues before rendering; the tool does not transcribe or synthesize. Only pass scene scripts you trust: Blender executes them as Python. Use no third-party assets unless their rights are clear.

- [Production playbook](guides/production.md): story beats, motion, timing, sound, and review.
- [Bring your own renderers and voices](guides/integrations.md): connect separately installed tools through local files.
- [Format and scene API](guides/format.md): manifest fields and script contract.
- [Provenance](PROVENANCE.md): what ships and what deliberately does not.

MIT covers this repository’s original source, docs, and demo. Blender and FFmpeg are external tools with their own licenses; they are not bundled.
