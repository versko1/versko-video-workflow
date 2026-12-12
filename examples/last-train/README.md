# The Last Train

A 10-second vertical retro 3D showcase. The porter is not a flat image: Lio has separately animated hips, knees, shoulders, elbow joints, and a swiveling head. The train is a separate moving assembly with real sliding doors; the moon is a rotating mesh.

| Time | Shot | Action and sound |
| --- | --- | --- |
| 0–2.6s | Train arrival | The carriage moves across the opening frame; low rail bursts accompany the move. |
| 2.6–5.8s | Door and reaction | The doors part; the porter walks toward a passenger nobody expects. The latch and steps land on visible motion. |
| 5.8–10s | Catch and departure | Lio reaches for the moon, which tumbles forward and settles in his hands. A short chime follows the catch. |

The demo is carried by captions and synthesized effects; no voice, music, or stock audio is used. The downloadable copy is compressed for preview. Render a higher-resolution copy locally:

```sh
python3 scripts/workflow.py render examples/last-train/plan.json \
  --scene examples/last-train/scene.py --out build/last-train
```

The film, scene script, and timeline are original. To try another beat, move one effect marker and one matching keyframe together, then render again.
