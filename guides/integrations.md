# Work with other production tools

The project does not install or redistribute other renderers, TTS models, or asset packs. The file boundary lets an agent use tools you already trust without building their account assumptions into this skill.

| Stage | Bring in | Keep for the next stage |
| --- | --- | --- |
| Story | An original script or authorized script | Timestamped shot table and independent short-form hooks |
| Animation | A reviewed Blender scene or separately licensed renderer, such as an installed Boris workflow | Rendered PNG sequence or standard MP4 and the editable source |
| Voice | A recorded WAV or a cleared voice generated with your chosen provider | Dry takes, signal levels, and real line/word timings. Never include credentials. |
| Assembly | Local FFmpeg or an editor already configured for the project | Narration, Foley, music, captions, and full-quality scene renders on separate tracks |
| Packaging | A passive preview in the actual target aspect | A representative thumbnail, checked MP4, artifacts and credits |

If a tool requires credits or uploads audio, stop and verify the owner's permission before using it. If a requested tool isn't available, say so before substituting another. An already rendered scene is reusable footage in your editor, not a Blender scene: don't pass HTML, archived engines or a video to `--scene`, which takes a reviewed Python script.

For longer work, the useful sequence is rough timing → acted pilot → final mix and edit. Make a dialogue pilot with visible reactions, preview it before rendering every shot, and derive vertical cuts with their own framing rather than cropping a finished wide export blindly.
