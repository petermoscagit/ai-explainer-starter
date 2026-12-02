# Explainer video template (Remotion)

The video code to start from. Every scene is built in code and starts on a spoken word, so a new voice take re-times the whole video by itself. The full process is in `../../EXPLAINER-PLAYBOOK.md`; the rules for pictures, screens and diagrams are in `../../EXPLAINER-VISUALS.md`.

## See the sample first

The template ships with one small sample: about 40 seconds on how the template turns a script into a video (a title card, three screens with typed text, one simple diagram, a closing line and an end card). Render it once before you change anything:

```sh
cp -R templates/explainer-remotion ~/my-first-video     # any folder you like
cd ~/my-first-video
npm install
npx remotion studio src/index.ts                        # watch it in the browser, scrub, change things live
npx remotion render src/index.ts Explainer out/sample.mp4 --log=verbose
```

The sample is silent. Its `src/words.json` (when each word is spoken) and `src/captions.json` (the drawn-on captions) hold placeholder timings for the script written as comments in `src/Video.tsx`, at about 140 words a minute. They are there so the sample builds and shows the captions; they don't match any real voice. When you voice your own script, `tools/vv.py` writes both files from the real take (next section), and the placeholders go away.

## Start a new video

```sh
cp -R templates/explainer-remotion <your code folder>
cd <your code folder>
npm install
python3 <kit>/tools/vv.py words <clean take.wav> -o src/words.json      # word times from your voice take
cp <clean take.wav> public/voice.wav
```

Then in `src/Video.tsx`:

1. Set `VOICE = "voice.wav"` (the sample has `null`, so it renders without sound).
2. Set `AUDIO_END` to the take's length (`vv.py words` prints it).
3. Replace the sample scenes with your own, in the order the words are spoken. Each scene is one `add(...)` line with the narration line above it as a comment, the way the sample does it.

Pictures go in `public/` (clips in `public/clips/`, stills in `public/img/`, icons for diagrams in `public/icons/`).

Drawn-on captions (optional): `vv.py captions src/words.json -o <cuts folder>/captions.srt --audio <take.wav> --drawn .` writes `src/captions.json`. To turn them off, put `[]` in that file.

Check, look, render:

```sh
mkdir -p out                                                                        # the folder for test frames, renders and the log
npx remotion compositions src/index.ts --log=verbose | grep TIMING                  # 0 problems to go on
npx remotion still src/index.ts Explainer out/test.png --frame=600 --log=error      # look at one frame
npx remotion render src/index.ts Explainer out/cut1.mp4 --concurrency=8 --crf=18 --log=verbose > out/render.log
grep -o "LAYOUT .*" out/render.log                                                  # 0 lines to go on
```

## Your look

`src/brand.ts` holds the colors, an optional logo for the end card, and an optional backdrop image. Every value there is a placeholder: a neutral dark palette that works as is. Change the values (6-digit hex colors), keep the roles: `accent` marks the one point that matters in a scene, `cool` is supporting emphasis, `mute` is for parts not spoken yet.

The font is IBM Plex Sans from Google Fonts. To use another Google font, change the `loadFont` import at the top of `src/ui.tsx`. To use a font file you own, put it in `public/fonts/`, load it with the browser's `FontFace` API before the first frame (Remotion's `delayRender`/`continueRender`), and set `FONT` in `src/ui.tsx` to its family name. Font files carry their own licenses; check yours allows embedding in video.

## Files

- `src/Video.tsx`: the sample timeline. Read it top to bottom: it shows every basic pattern (a scene per narration line, cues from words, typed text, a diagram that builds word by word, chapters, an end card).
- `src/timeline.tsx`: the timing. `at("phrase")` returns when that phrase is next spoken (searching forward from the last match, so call it in spoken order); `start("phrase")` is a scene start just before that word; `add(t, scene)` adds a scene; `cue(t)` registers a build time that isn't a word; `settle(END)` holds any build that would flash (each build stays on screen 1.5 s, each scene lasts 2 s; the next scene may start up to 1.5 s late) and prints a report. Scenes crossfade (0.3 s). It also checks layout during the render: once per scene, when every build is on screen, each piece of text is measured, and text that spills out of its box (card, chip) or off the frame prints a LAYOUT line. Give text boxes `minHeight`, never a fixed `height`.
- `src/ui.tsx`: colors (from `brand.ts`), font, and the timing helpers: `useIn(t)` fades in when the narration reaches time `t`; `useGrow(t)` springs a bar or shape from 0 to 1. Small blocks: `Screen`, `Kicker`, `Appear`, `Box`, `Arrow`, `Chip`.
- `src/brand.ts`: your look (placeholders).
- `src/scenes.tsx`: ready-made scenes. Change the wording through props; keep the mechanics.
  - Text: `Title`, `Typed` (a line that types itself out; register its end with `cue(typedEnd(text, t))`), `Statement` (a short line, used sparingly).
  - Footage and photos: `Clip` (a clip with an optional label), `Photo` (slow push-in), `PhotoStatement`, `PhotoChip`, `Frame`, `Triptych` (three photos appearing as each is named), `ThumbGrid`, `Annot` (marks drawn on a frame).
  - Numbers: `Bars` (horizontal bars from zero), `Range`, `BeforeAfter` (a bar shrinking to a shaded range), `Diverging` (gains and drops), `Waffle` ("30 of 50"), `Grow` (a count growing), `Gauge`.
  - Plans and ideas: `Flow` (A → B → C, each box on its word), `Roadmap` (a returning step-by-step plan, current step lit), `Checks`, `Score`, `Join`, `Gate`.
- `src/screens.tsx`: `Opening` (a short clip or still under the first sentence, title set in code), `EndCard` (your logo if set, a line, an optional date and byline), `TwoTone` (a two-color headline), `Feature` (one fixed layout for feature screens: kicker, headline, up to three short points, a "why it matters" line, the picture large on the right; warns when a screenshot is shrunk below 80%), and scenes for product videos: `Footage` (a demo clip or screen recording with a chip), `Shot` (a screenshot over its blurred copy, with dashed boxes in source pixels), `Pair` (two screenshots, each appearing when named), `Tracker` (a process strip across the top of a scene, current step lit).
- `src/capture.tsx`: `Capture`, the screenshot and PDF-page scene for product videos: the camera moves on a cue then holds still, views stay inside the safe area, solid highlights with a spotlight (an overlapping one replaces the last), chips on a dark band. `FileDrop` shows a file being dropped onto the screen.
- `src/diagram.tsx`: building blocks for a returning process diagram: `DiagramStage` (a blurred screenshot behind), `Card` (icon, title, short sub-label, fixed size), `column()` (even spacing), `FanIn`/`FanOut`/`Straight` (elbow connectors), `Camera` (eases to a part of the diagram, then holds). Rules: EXPLAINER-VISUALS.md, "Screens and diagrams".
- `src/mock.tsx`: mock product screens built in code (`MockWindow`, `Pointer`, `Field`, `Button`, `MockTable`), for when you have no footage and can't use screenshots.
- `src/progress.tsx`: a small "where we are" strip (chapters as dots, the current one lit) at the top left of every scene. `chapter("Name", start("…"))` at each chapter's first scene turns it on; scenes added with `{ map: true }` or `{ opening: true }` hide it.
- `src/captions.tsx`: drawn-on captions from `src/captions.json`, one phrase at a time, bottom centre. The layout check keeps scene text out of that band.
- `src/slides.tsx` and `src/Video.from-slides.tsx`: a video made from an HTML deck without a hand-written scene list (SLIDES-AND-VIDEO.md). `vv.py slides` captures each slide state and writes `src/states.json`; copy `Video.from-slides.tsx` over `Video.tsx` to use it.
