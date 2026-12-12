# Production playbook

## Before animation

Work backward from a payoff that makes sense in one image. A sequence has more momentum when a viewer can see an action and its consequence: a miniature lighthouse flashes, another light answers, something rises. A narration line should add cause, character, or stakes instead of naming everything on screen.

Use a table with these columns, even for a one-shot film:

| Time | Audience sees | Character or camera motion | Audio | Check |
| --- | --- | --- | --- | --- |
| 0–1.2s | The lamp blinks twice | Push in slightly while the light punches in and out | Two short tones | Visible on first frame |
| 1.2–5.3s | The water answers | Something arcs upward; camera eases toward it | A low thud as it breaks the surface | Clear silhouette |
| 5.3–8s | The visitor makes its own light | Light opens, settles, then dims | A brief brighter tone | The reveal reads without audio |

## Animation and sound

- In 3D, use actual geometry, parallax and independent motion. For a character, begin with a hip, head, shoulder and elbow hierarchy. Animate anticipation, contact and recovery; offset body parts so they do not all stop at once.
- In 2D, move and articulate separate parts, redraw key poses and use controlled holds. Limit camera moves so they frame the subject rather than masquerade as animation.
- For a clean mix, place a sound on the action first. Add air or room tone only if it helps. If scoring under speech, duck music and check the mix through small speakers as well as headphones.
- Use the actual voice track, not a word-count estimate, to place captions. Split at phrases and leave enough breathing room to read them. Check lower-third overlays for collisions with the visual reveal.
- For longer work, render scenes as separate outputs, match settings on each scene, then join and check transitions. The starter renders one scene from a single reviewed Blender script.

## Finish checks

1. Sample early, middle, final frames. Watch the whole video once in real time and once muted.
2. Check contrast, caption timing, pace, motion and unexpected silence.
3. Decode the delivered file and confirm duration, aspect, and streams. The CLI does this; `qa.json` is not a substitute for visual review.
4. Record provenance and any required credits. If a source is private, unknown, or not licensed for the destination, remove it before packaging.
