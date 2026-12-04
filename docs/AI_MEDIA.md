# AI stills and motion clips (when mixing generated media with code)

`essayfilm/` draws 16:9 essay films purely in Python with zero generative models. When a Quick Hits short, trailer, or
mixed-media piece incorporates generated stills or motion clips alongside procedural typography and audio, follow these
hard-won rules so reference objects hold their shape, frame rates stay smooth, and physics glitches never reach a post.

## 1. Model pipeline: restyle stills first, animate second

- **Restyling video directly bleeds color and geometry.** Video-to-video restyle models (such as Runway `aleph2` on
  `POST /v1/video_to_video`) redraw key objects in the palette of the prompt (putting neon rims or purple/red cast onto
  matte-black hardware), even with explicit keep-prompts. Note also that `aleph2` bills in whole ceiling seconds: a
  `3.00 s` clip costs 84 credits while `2.95 s` costs 56 credits.
- **Image restyle -> image-to-video preserves subjects.** Generating or restyling a still first with Gemini image
  models (`nano_banana_2.1` via Runway `POST /v1/text_to_image` with `referenceImages`) held reference object color,
  shape, and placement across 28 of 28 tested style presets.
  - Use `768:1376` (4 credits) to test a new visual style on a single still.
  - Render `1536:2752` (6 credits) for masters that feed into video generation.
  - Small surface logos on chest-scale props often simplify away during style transfer; composite original pixels back
    over a mask ellipse if exact micro-markings matter.
- **Animating keyframes (`kling_4`):** Send a `9:16` still with `ratio: "auto_1080p"` (outputs `1080x1920`, `24 fps`,
  `5 s`) plus any object reference photo in `references`. Not every video model accepts an end keyframe (`gen4.5` takes
  first frame only; `kling_4` accepts first frame, last frame, and reference images; `veo3.1` blocks child faces and
  struggles on tight first-person POV hands).
- **Procedural alternative (zero credits, exact pixels):** Before spending credits on style variants, consider numpy
  shader passes (duotone neon, halftone photocopy) with an alpha keep-ellipse protecting key subject pixels. Note that
  halftone photocopy shaders require bright midtones; dark scenes collapse to flat black silhouettes.

## 2. Prompting and keyframe pair rules

1. **Describe left and right relative to the camera, never the subject.** Prompting `"a woman from her right side"`
   frequently faces the subject toward frame-left so the camera sees her *left* ear. Spell it out three ways:
   `"she faces the right edge of the frame, the camera sees her right cheek and right ear, single object only"`.
2. **Forbid text and camera HUDs explicitly.** Naming media styles like `"skate video"`, `"zine"`, or `"photocopy"`
   causes models to stamp `"REC"`, `"ZINE"`, `"PROCESS NOTES"`, or toy brand marks on plastic studs. Append
   `"picture only: no words, no letters, no numbers, no arrows, no camera UI"`.
3. **Never name unwanted elements (negative-prompt backfire).** Prompting `"the air stays clear, nothing rising from
   the metal"` on a welding shot produced thicker blue smoke that lingered after the arc stopped. Describe only the
   desired light and surface state (or show the finished bead after the arc).
4. **Anchor body position across first/last frame pairs.** If frame 1 has an arm entering top-right and frame 2 puts
   the torso frame-left, the video model has to swing the whole body violently across the canvas. Generate frame 2
   using frame 1 as a reference image (or vice versa) with explicit frame coordinates.
5. **One physical goal per 5-second clip.** Asking a hand to release one object and pick up another caused a sudden
   1-frame reframe mid-clip (`mean pixel delta = 24` vs `2` on surrounding frames). Give each clip one continuous
   action (object already held, then set down).
6. **Keep everything inside the crop.** If hands or connectors sit just outside a `9:16` crop, the video model will
   invent new parts inside the frame around `0.5 to 0.7 s`, or pull wider than the starting still.

## 3. Mandatory clip QA before rendering a piece

Never trust `"task succeeded"` as proof a clip is usable. Across one 50-asset batch, visual inspection caught
hallucinated words, wrong prop colors, redrawn backgrounds on frame 0, mid-clip hard cuts, and impossible physics.

1. **Match timeline FPS (`24 fps`):** Render clip-based timelines at `24 fps` so every fifth frame is not duplicated.
2. **Compare frame 0 against the input still:** Image-to-video with an extra reference photo sometimes redraws the
   entire room from frame 0 or inserts a hard camera cut mid-clip (6 of 19 audited 5-second clips had an internal cut
   or whip-pan around `2.5 to 3.3 s`). Run `python tools/check_video.py motion clip.mp4` to flag internal cut frames
   automatically, and keep each shot strictly on one side of any internal cut. If you reuse the second half of a clip
   as a later close-up shot, advance forward in time and tighten the crop by at least `17%` (`<= 0.83x` height).
3. **Inspect interlocking physics at 6 to 8 fps:** Video models fail most often where small rigid parts meet (locks
   floating through hasps, tools morphing mid-grip, fingers regripping pliers three times in two seconds, gloves
   melting into metal). Extract frames across the exact crop window at 6 to 8 fps and inspect them full-size. Record
   bad clip IDs or unusable time ranges in a local `clip-faults.json` blocklist so batch scripts refuse them.
4. **API key and credit hygiene:** Never pass API keys inline in shell commands. Read secrets from environment
   variables or `0600` files outside git. Track credit spend by summing per-task `cost.credits` in a local ledger JSON
   rather than diffing organization balance (which moves when other jobs run concurrently).
