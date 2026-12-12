# Plan format v1

A plan is plain JSON. `version` is 1, `format` is `vertical` (540×960) or `wide` (960×540), and `fps` is one of 12, 16, 24, 25 or 30. Set `duration` in seconds from 1 to 60, in whole frames at the selected rate. Required arrays can be empty:

- `captions`: `{"start":0.2,"end":1.5,"text":"A caption."}`. Times are seconds, sorted and non-overlapping; use at least 0.25s. Captions are plain single lines up to 100 characters. A sidecar SRT is always written.
- `effects`: `{"at":1.5,"kind":"thud"}`. The built-in kinds are `ping`, `thud`, `spark`, `rail`, `latch`, and `step`. These are generated from oscillators and deterministic noise, not sampled audio. Each effect must finish before the video ends.

The renderer invokes your reviewed Blender Python script with five positional arguments after `--`: absolute frame folder, fps, frame count, pixel width, pixel height. Your scene must write a contiguous PNG sequence `0001.png` through the requested count. See `examples/lantern/scene.py` for an implementation. The scene is trusted executable code; a plan cannot supply a script path or shell command. Provide narration and music separately if you have permission to use them. Paths are passed as arguments, not as shell strings. The wrapper does not upload files and the built-in example makes no network requests. A third-party Python script can do more, so review it first.
