---
name: explainer-video
description: Use when the user wants to make or revise a short narrated explainer video with this starter kit, e.g. "new explainer video", "re-voice this", "add captions", "check this cut", or anything in a project folder that has a VIDEO-VERSIONS.md. Also slides that should become a video, or a deck and a video made together ("slides and video", "turn this deck into a video"): SLIDES-AND-VIDEO.md and the deck template. Videos are built in code with Remotion from real footage, built charts and diagrams and a few AI stills (EXPLAINER-PLAYBOOK.md, EXPLAINER-VISUALS.md), voiced with Google's Gemini voice (paid) or Kokoro (free, on the Mac) through tools/vv.py, and checked by Claude and Gemini reviewers before the user watches.
---

# Explainer video

This skill folder is the kit itself: `setup.sh` links the folder you downloaded to `~/.claude/skills/explainer-video/`.
Read `EXPLAINER-PLAYBOOK.md` and `EXPLAINER-VISUALS.md` before the first step. Code template:
`templates/explainer-remotion/`. A deck that becomes the video: `SLIDES-AND-VIDEO.md` and `templates/slides-html/`.
Review briefs for the reviewer sub-agents and Gemini: `templates/review-briefs.md`. If the project already exists,
read its `VIDEO-VERSIONS.md` first.

Tools: `VV=~/.claude/skills/explainer-video/tools/vv.py` (`python3 "$VV" --help`). Run
`python3 "$VV" setup-check` once per session. If anything is missing, point the user to `SETUP.md` in the kit folder
(it walks a new Mac through Homebrew, `bash setup.sh`, Node and the Google AI Studio key).

The work is agent-assisted: you (Claude) do the steps and the checks; the user makes the calls on what the video
says, how it sounds and how it looks.

## How to work with the user

- **Agree the process first, then one step at a time.** For new work, propose the steps in a few lines and wait.
  Stop after each step so the user can react. Finish what they asked (gather, check, report) before starting the
  next thing.
- **The user judges by ear and by eye.** Get a voice take and a cut in front of them early; keep read-through
  rounds short.
- **Do the busywork for them.** Put text they'll paste on the clipboard (`pbcopy`); `open` files they need to watch
  instead of handing them a path. Open audio and video with `open -a "QuickTime Player"`: a plain `open` on a .wav
  can launch the Music app. Say what a file is in plain words ("the budget video, cut 5, with the new chart"), not
  just its filename.
- **Plain language, one recommendation.** Lead with the outcome; skip ffmpeg jargon unless they have to act on it.
  Every question stands alone: say what is on screen now, what each option changes and which you recommend, with
  no pointers back to "option (b)" or a table further up.
- **Narration is the user's reputation.** Plain speech a colleague would say. No AI-writing tells: "It doesn't X.
  It does Y.", dramatic fragments, slogan endings, stacked triplets for rhythm, reveal-style setups.
- **Match the effort and money to the video.** State the cost before anything paid that adds up (a batch of clips,
  many re-voices), and say before anything is sent to an outside service (Google, Codex) so nothing confidential
  leaves the Mac without the user's say-so.
- **Iterate free, spend once at the end.** Build the cut with free means (placeholders, built graphics, single
  re-voiced lines) until it's settled, then propose the paid pictures once, with the cost.
- **Hand over one file at a time.** When they'll upload or send a file, give one file, named by what it is with its
  length and size ("the 7:35 explainer with the fix, 55 MB"), and say what it replaces, or that it replaces nothing.
  Refer to videos by plain names, never "cut1". If they're alarmed, the first line says whether anything is actually
  wrong, with the evidence, then the one action if there is one.
- **A new version on a shared host replaces it for everyone with the link.** Shared folders and video sites keep one link
  per entry. A fix of the same video is a new version. A different video, or the same one for a different audience, is a
  new entry. Say which before they upload.
- **Reviews by fresh eyes.** Use sub-agents for reviews, so the reviewer hasn't seen your reasoning, and Codex as a
  second reviewer when it is installed. Tell the user which reviewers ran.
- **The user's notes become checks.** When they flag something in a cut, fix it in the template, a `vv.py` command
  or a written rule so it can't come back, then regenerate. Don't just patch the one video.

## Which command at which step

Step numbers are EXPLAINER-PLAYBOOK.md's. Prices change; check the provider's pricing page before a batch.

| Step | Command | Then |
|---|---|---|
| New project | `python3 "$VV" new-project "<project folder>"` | Folders + versions log. Ask the user where the project should live if they didn't say. |
| Slides to video | `python3 "$VV" slides <deck.html> --code <video code>` then `"$VV" names script.md` | Deck from `templates/slides-html/`; see SLIDES-AND-VIDEO.md. Captures every state, writes `src/states.json` and `script.md`; `Video.from-slides.tsx` builds the scenes. Diagrams: claims in `DIAGRAM-CLAIMS.md` first, then the picture check by a fresh reviewer and `--reviewed` (step 4b); it lists slides changed since. |
| Names | `python3 "$VV" names script/<vN>.md` | Names, acronyms and odd words the voice may get wrong. Fix each with a style note (`--style "friendly. Say Kowalski as koh-WALL-skee"`). |
| Voice it (Google) | `python3 "$VV" voice script/<vN>.md -o voice/<name>.wav` | Under about 3 minutes, voice the whole script in one pass; longer scripts in 150 to 250-word sections, then `"$VV" join`. Use `--style "friendly"`, then the pace check. Default voice Enzo on gemini-3.8-flash-tts: paid, about 5 cents per 4-minute take, about 11 cents from Jan 1, 2027 (checked Dec 2026). Key: `python3 "$VV" set-key` once per Mac (the user copies the key first). Re-voice one line with `--line "..."`. |
| Voice it (free) | `~/.kokoro/bin/python -I ~/.claude/skills/explainer-video/tools/local_voice.py <section.md> af_heart voice/<name>.wav` | Kokoro runs on the Mac and costs nothing; `setup.sh` offers to install it (steps also in the script's header). Same checks as a Google take. |
| Test a new voice or take | `python3 "$VV" compare a.wav b.wav [c] --ask "<the one thing to judge>"` | Opens a blind A/B/C page; the user ranks, reveals, pastes results. Always include the current version. |
| Check a take | `python3 "$VV" check-take voice/<take>.wav --script script/<vN>.md` | Lines flagged "possibly not spoken": listen to the spot (transcribe that stretch) before telling the user. Lines flagged "added, not in the script": the voice model invented or repeated words (Dec 2026: a whole sentence, then a repeated paragraph); re-voice that piece shorter and check again. Run it on every section before joining (or on the whole take, if voiced in one pass). |
| Clean it | `python3 "$VV" clean-take voice/<take>.wav` | Writes `<take>-clean.wav`: whine notched, first minute evened out, -16 LUFS. |
| Mouth clicks | `python3 ~/.claude/skills/explainer-video/tools/clickscan.py voice/<take>-clean.wav` | Lists possible clicks in pauses. Listen to each before fixing; the fix method is in the script's header. |
| Word timings | `python3 "$VV" words voice/<take>-clean.wav -o <code>/src/words.json` | The Remotion timeline cues every scene from these. Redo after any re-voice. It clears `src/captions.json`, so a video with drawn-on captions needs `captions --drawn` again before the render. |
| Pace | `python3 "$VV" pace voice/<take>-clean.wav --words <code>/src/words.json` | Target about 185 to 195 words a minute overall (listening tests, Oct 2026). Says whether the talking or the pauses are slow and what to do. `vv.py trim-pauses voice/<take>-clean.wav -o voice/<take>-trimmed.wav` shortens pauses over 1 s (Kokoro leaves long ones) and says what to redo, and `vv.py pauses` widens sentence pauses for a dense video. |
| AI still | `python3 "$VV" still "<prompt>" -o footage/ai-stills/<name>.png` | Paid, about 3 cents (checked Oct to Dec 2026). `--size` (default 2K); `--edit` takes several reference pictures ("Use Image 1 for..."). Look at it before use. Never for numbers or words. |
| AI clip | `python3 "$VV" clip footage/ai-stills/<name>.png "<what moves; camera fixed; no text, logos or added people>" -o footage/ai-clips/<name>.mp4` | Paid: about 62 cents per 6 s at 1080p with Gemini Omni 1.2 Flash, the default (Gemini key; up to 15 s; Oct 2026). Backup `--model kling` through Runway (`vv.py set-key --runway`; try one shot first, a refused clip is still billed). Writes a silent clip plus `-end.jpg`. In the template, use the .mp4 wherever a photo goes (`Photo`, `PhotoChip`, `PhotoStatement`, `Triptych`); `rate` 0.8 to 1 stretches it over a longer scene. Look at a contact sheet first. |
| Stock clip | `python3 "$VV" stock "<the line>" --query "<what's in the shot>" -o footage/stock/<name>.mp4` | Pixabay search (free key, `set-key --pixabay`); Gemini picks the best fit or says none fits. Look at it with the voice before use. |
| Captions | `python3 "$VV" captions <code>/src/words.json -o cuts/<cut>.srt --script script/<vN>.md --embed cuts/<cut>.mp4` | .srt and .vtt files plus a "(captions)" copy of the cut with a caption track; `--drawn <code>` for captions drawn on the picture. |
| Check a finished cut | `python3 "$VV" check-cut cuts/cutN.mp4` | Every cut, before the reviewers: empty or black screens of 1.5 s or more and still holds of 8 s or more, with a frame sheet (`cutN-check.jpg`). A report, not a failure: look at each frame; fades and planned holds are fine. On the dark template, a screen with only the progress strip and a caption counts as empty. |
| Gemini review | `python3 "$VV" review cuts/<cut>.mp4 --brief <brief.md> --with script/<vN>.md` | Brief is in `templates/review-briefs.md`. Paid, about 15 to 20 cents for a 5-minute cut (checked Oct to Dec 2026). Sends the whole cut to Google, so nothing confidential goes in it without the user's say-so. |
| Music | `python3 "$VV" bed "<what the video is about>" -o music/bed.mp3`, then `python3 "$VV" music cuts/<cut>.mp4 music/bed.mp3 -o cuts/<cut>-music.mp4` | `bed` is paid, about 8 cents a track (Oct 2026). For videos people watch on their own screens; keep the cut without music for a live talk. `--between` puts music only in the pauses. |
| Chapter clips | `python3 "$VV" chapters cuts/<final>.mp4 --code <video code> [--offset 3.5]` | For the approved cut, when it has two or more chapters: a clip per chapter in `<cut> chapters/`, each with .srt/.vtt and a "(captions)" copy. Chapters come from `chapter()` calls in the template timeline; or `--words <code>/src/words.json --chapter "first words" ...`. `--offset` = seconds of title card joined in front. Watch the first and last second of each clip. |
| Cut existing footage to the voice | `python3 "$VV" shots footage/<source video>.mp4`, `python3 "$VV" sentences voice/<take>-clean.wav`, then `python3 "$VV" build cuts/<name>-edit.json` | For a video made from existing footage rather than built in code. See the edit list below. |

After every cut: `open` the video for the user and add a row to `VIDEO-VERSIONS.md` that says what changed and why.

## Writing an edit list (footage cut to the voice)

Save next to the cut as `cuts/<cut name>-edit.json`. Paths are relative to that file.

```json
{"video": "../footage/<source video>.mp4", "audio": "../voice/<take>-clean.wav", "output": "<Plain Name> - Cut 1.mp4",
 "fade_out": 1.0, "zoom": "auto",
 "shots": [[6.6, 32.0, 37.5, "chair at window"],
           [15.13, 8.7, 15.15, "empty office"],
           {"end": 22.0, "from": 0, "to": 0, "note": "fixed inbox frame", "src": "../footage/inbox-fixed.png"},
           [27.31, 22.4, 27.95, "worried at counter", {"zoom": "none"}]]}
```

Each shot: `[ends at this time in the finished video, source start, source end, note]`. A shot runs from the
previous shot's end to its own end. The builder trims a source stretch that's too long and slows one that's too
short (warns above 1.25x, refuses above 1.35x). `"zoom": "auto"` gives a 5% slow zoom, alternating in and out, to
any shot that's more than half frozen.

How to choose shots:
- One shot per sentence, changing at the sentence's `cut` time; merge a sentence under about 2 s into its neighbour.
- Pictures in story order; never reuse a shot; prefer long, moving shots (low `frozen` in `shots.json`).
- Show the user the contact sheets from `vv.py shots` and leave out anything they drop. Check shot edges in a few frames so a
  neighbour doesn't bleed in.
- Open on a strong establishing shot; end on a visual bookend if the footage has one.
- Garbled on-screen text in a frame: export the frame, fix the words with an image-editing model (`vv.py still
  --edit`, "change only these words..."), and use the fixed image as a still shot (`"src"`).

## When something new is learned

If the user's feedback or a failure teaches something reusable, update `EXPLAINER-PLAYBOOK.md` or
`EXPLAINER-VISUALS.md` (and `tools/vv.py` if it's mechanical), with the date. Test any change to `vv.py` on a real
take or cut before saying it works.
