# Lab notes (optional reference)

_These are the kit maker's dated lab notes from Oct to Dec 2026. Prices, models and services may have changed since. The main docs (`EXPLAINER-PLAYBOOK.md`, `EXPLAINER-VISUALS.md`, `SLIDES-AND-VIDEO.md`) hold the rules; this file holds the evidence and the smaller traps behind them._

## More traps

The most common traps are in `EXPLAINER-PLAYBOOK.md` ("Traps"). These are the rest, roughly in the order they were hit.

- **Stock photo APIs are thin.** Pexels had paused new API keys (checked Nov 29, 2026), Openverse has little for specific sports or tech scenes, and Google image search can't be called from code.
- **A clip shorter than its slot** freezes or shifts what follows. Set `rate` (down to about 0.8) or `from`, or split the slot between two clips.
- **Your ffmpeg may have no text filter** (drawtext), for example a build without freetype. Put all text in the Remotion build.
- **Too slow for a viewer.** A cut ran 154 words a minute and one viewer found it too slow. `vv.py pace` showed the talking was slow (164 words a minute while talking, only 3 pauses over 1 s), so the fix was the voice style, not the pauses. (A first estimate from word start times blamed the pauses, because that method counts each sentence's last word as pause. Measure pauses from the audio, as `vv.py pace` does.) "Unhurried" in the voice style came from fixing a 194-words-a-minute take and overshot. This is why the playbook has a pace check in step 5. If a viewer means "takes too long to get to the point", that is a script cut, not pauses.
- **Builds that flash.** Each picture element appeared on its word and the scene cut on the next sentence, so a build near the end of a sentence showed for a fraction of a second (the worst was 0.3 s), and every scene change was a hard cut. Neither reviewer could see it (Gemini samples at 2 frames a second, and the frame reviewer saw stills 3 s apart). Now `timeline.tsx` holds every build 1.5 s, makes every scene at least 2 s and crossfades. On one video it held 8 scenes automatically.
- **Text spilling out of a card.** A two-line label overflowed a card with a fixed `height`. The layout check in `timeline.tsx` now measures every text element when its scene is fully built. It has to measure after the frame is laid out (it uses `delayRender` and a short timeout). Measured straight away, Remotion's frame is still 0x0 and every element looks off-frame. Fixing the overflow by letting the card grow made the two cards unequal: put cards in a row with `alignItems: "stretch"`.
- **Diagram boxes overlapping each other.** Absolutely placed cards whose labels wrapped grew into the box below, and the old layout check passed it (no text left its own box). `timeline.tsx` now also logs LAYOUT when two bordered boxes overlap.
- **Word timings for the first word of a sentence** sometimes snap to an even step (102.58, 104.58, ...), so a scene can start up to half a second early. Harmless: the timing check holds builds anyway. Check the gaps between words if it looks wrong.
- **The voice model misreads app labels that start with a verb or particle.** "You check it in <To X>" came out as "check it in, to X". Don't put a label that starts with "To" right after a phrasal verb. Rephrase ("You look it over in <To X>").
- **A dense explainer feels a little fast: widen the pauses, not the voice.** At 180 words a minute, a diagram explainer that adds a label on almost every sentence felt "slightly fast ... covering a lot of detail in a short amount of time". `vv.py pauses <take> --words <words.json> -o <paced.wav> --chapter "<first words>" ...` adds 0.5 s after each sentence and 1 s before each chapter, in real silences only, and checks each one by transcribing both sides. The timeline then held 6 builds instead of 13. Never place a pause at "the quietest point near a whisper timing": whisper stamps sentence starts early, and the first try put half-second gaps inside "Mon|day" and between "your" and "doctor", which a listener heard as skipped words. Whisper's word gaps don't show silences either (it stretches each word to meet the next), so a gap check on a transcript passes broken audio.
- **Dropping half a sentence without re-voicing.** When the voice pauses at a clause break ("...covers the first visit, | and after that..."), cut the audio in that silence, check with whisper that the first half sounds like a full sentence, join it to the next sentence with about 0.3 s of silence, then redo `words` and `pauses`. No Google call, and the voice stays the take you already heard. Your ear decides whether the falling tone sounds finished.
- **Whisper timings can't tell a spelled acronym from a word:** it squeezes them. Measure the speech burst in the audio (silencedetect, or astats in small blocks) or ask Gemini in the review brief ("is the acronym spelled as letters?").
- **ffmpeg's `enable=` only switches at the start of an audio block.** `volume=...:enable='between(t,a,b)'` on a click a few milliseconds long silently did nothing, because the blocks were longer than the window. Put `asetnsamples=n=24` in front (0.5 ms blocks at 48 kHz), then check the level in that window went down.
- **A "pop" Gemini hears can be a hard consonant, not a click.** `adeclick` left it alone. Turning that 50 ms down about 9 dB with short ramps fixed it on Gemini's re-listen. Map levels in small blocks first, and read the sample rate before converting block numbers to seconds.
- **A running example has to close for every option.** One question sent to three approaches made the differences clear, but a post-delivery audit found two beats that didn't close after two reviews had passed the cut: the "out of date" state never showed the stale answer, and one approach's on-screen reasoning steps assumed their own answer. Rules: each option visibly answers the same question. A before/after shows both states. Reasoning steps start from a fact that is on screen. The example never asks one option a harder question than the others. Each option gets its trade-off. (The frame reviewer brief checks this as item 6.)
- **React hooks inside a condition crash the render** ("Minified React error #310"): `lit={useO(a) > 0.9 && useO(b) < 0.5}` skips the second call on some frames. Compute every `useO()` at the top of the component.
- **zsh in shell commands:** `$P[A]` inside an ffmpeg filter string is read as an array subscript (write `${P}[A]`), and `set -- $var` doesn't split words (write `${=var}`). Both failed silently or with an odd ffmpeg error.
- **After the last fix round, run a drift audit.** A fresh sub-agent with frames every 2 s, the captions, the brief, the decisions log and the sources, asked for FALSEHOOD / GUESS / DRIFT / GAP. It found two real story gaps and stale brief lines that the cut reviews had passed.

- **A caption fixed by hand goes in words.json too.** `chapters` builds each clip's captions from words.json, so hand
  fixes made only in the full video's .srt came back wrong in the clips. `chapters` now compares the clips' captions
  with the cut's .srt and lists any difference.
- **Screenshot views need room at their edges.** Where a view cuts through a screenshot, its window fades over 28 px,
  and text and highlights in that fade get lost. Leave about 40 px of the screenshot's own margin around what matters,
  or take the view to the picture's edge. The layout check flags a highlight within 40 px of a faded edge. It can't see
  plain text near an edge, so look at each screenshot frame too.
- **A new video built from an older project's code folder misses the template's newer checks.** When starting from
  another project's code, copy `src/timeline.tsx` (and any other checked file) from `templates/explainer-remotion/` first.
- **Drawn-on captions plus a caption track show twice.** QuickTime turns an embedded track on when the file opens. With
  drawn-on captions, share the clean cut. The .srt is there for players that need one.
- **Chapter clips open on the crossfade into their Part card.** The first 0.3 s still shows the previous part fading
  out. Start each clip after the first about 0.35 s later (trim its .srt/.vtt by the same amount), and add the end card
  to every clip but the last, so a part sent on its own still ends on the card.
- **Joining two finished videos into one:** don't stitch the finished files. Re-render each half from a copy of its code
  folder, with part cards renumbered "Part N of M", the tracker listing every part, and the second half's opening card
  removed. Join the first half (cut just before its end card) to the second half with a 0.3 s fade, then one music bed
  over the whole and the two .srt files merged with the offset. With more than six parts the tracker text shrinks to fit.

## AI video clips: test results (Oct to Nov 2026)

**Oct 17, 2026, six stills.** Omni and Veo 3.1 Fast were both good on tennis and a laptop screen. On acrobatics only Omni held up (Veo's trampolinist floated and landed off the bed). Veo Lite added a person once and a logo once. Each clip took 30 to 55 s. Veo also added a person who wasn't in the still when the prompt mentioned one, so never mention a person who isn't in the still.

**Oct 22, 2026.** Veo's preview models left the Gemini API, so `--model veo-fast` is gone.

**Late Oct to Nov 2026, Omni against Kling.** On three people shots from the same 2K stills, Omni Flash (version 1.1 at the time; the default is now Gemini Omni 1.2 Flash) and Kling 4.0 (through Runway) looked the same to the viewer, so Omni stays the default: cheaper, about a minute per clip against Kling's three to five, no Runway account, and none of its nine clips refused. Kling is the backup for a shot Omni can't get. Omni's early faults (camera drift, a removed cap coming back, an EXIT sign, staring at the lens) were mostly prompt faults: with the final prompts both takes of each shot were usable, and Kling only ever received those final prompts, so frame checks that seemed to favor Kling weren't a fair test.

**Refusals.** Seedance 2.5 refused realistic people pictures (its maker's filter) even from behind or showing only a hand, so don't plan on it for photoreal people. Runway charges for a refused clip: Seedance's refusal by its maker cost nothing, while Runway's own filter cost full price. Its filter rejected "finishes pulling the jacket down" over a picture with hands at the waist; "straightens his jacket" passed. Never resend a refused request, because repeated refusals can suspend an account. Try one clip on one shot before any batch.

**Prompt that held up:** "In a single continuous shot. Locked-off tripod shot; the camera does not move at all." plus one action, then "No signs. No on-screen text. No logos." A removed object (a cap taken off) stays removed only if the prompt says what happens to it afterwards ("from then on his head is bare").

## Cartoon characters (Dec 2026 test)

Four characters (one per idea, plus a person asking the question), flat cartoon style. About $3 in all at December 2026 prices: 14 stills, 5 clips, 6 voice takes, 3 Gemini reviews.

1. **A style reference.** You can use a reference picture for style ideas, with the owner's permission before you send their work to an AI service.
2. **Lineup first, then solos.** Make 3 versions of a lineup of the characters (top third left empty for a title), pick one, then make each solo scene with the lineup as an input image ("only for how the librarian looks"). All solos kept their character.
3. **A character who isn't in the lineup can come back as a copy of one who is.** The asker came out as another character's twin. Fix: "clearly a different person from everyone in Image 1" plus one distinctive feature (curly hair, a hoodie).
4. **Ask for an empty area for the words built in code** ("the right third of the frame is plain light grey wall"). It held in every solo.
5. **Name what's plain**: "every book spine, page, tab and cover is plain color or simple grey lines" kept text out. Then look at each still up close for logo-like marks: a round mark on a laptop lid read as a brand logo, and `vv.py still --edit` removed it ("remove the small round mark ... keep everything else exactly the same").
6. **Look at the cast together.** One of three lineups came back all men; another was picked (the contact-sheet check).
7. **Omni on flat cartoon stills: 5 of 5 usable on the first try** with "Keep the flat cartoon drawing style, outlines and colors exactly as they are", a locked-off camera and one small action that fits what's already in the still. The prompt review caught actions the still couldn't support (a character told to lean back further who was already nearly flat).

## Looked at and not adopted

Most of what the Nov 8, 2026 episode "Agentic Video Is Real" (The AI Daily Brief, aidailybrief.ai/e/2026-11-08) covered is what this kit already does: editing by asking Claude Code, Remotion animations, AI clips, an image API for stills, Gemini watching the cut. Its host also found animation works better than generated B-roll.

- **Remotion's official Claude Code skills** (`remotion-dev/skills`, reviewed Nov 11, 2026): not installed. They teach a Studio-first way of working that fights this kit: don't render unless asked, ElevenLabs for the voice, fixed-length scenes with packaged transitions, their own caption style and sketchy highlights. Two ideas worth taking, not built yet: read the video's length from the voice file (`calculateMetadata` with `getAudioDuration`) instead of typing `AUDIO_END`, and a test of a shared colour grade and grain over AI stills and clips (Remotion's effects package; needs a Remotion upgrade).
- **Gemini's agentic video mode** (`"processing": "agentic"` on the Interactions API, Google, Sept 1, 2026), tested Nov 11 on a 4-minute cut with gemini-3.8-flash against static 2 fps: same facts right, about 4.5 times the tokens and 4 times as long, and it invented an on-screen typo by misreading a line clipped at the frame edge. Google's own docs recommend it only for videos over 5 to 10 minutes. `vv.py review` stays as it is. It may be worth trying for long recordings (a webinar or a meeting to cut down).
- **ContentSkills** (github.com/blotato/contentskills, Nov 28, 2026): vertical social clips, face-tracked captions, posting through Blotato. AGPL, and it makes vertical clips where this kit makes horizontal explainers. Ideas taken: timestamped review notes, one-section previews, a contrast check, measuring a reference video's pace.
- **AI pictures with text in them** (GPT Image 2.6 and others): the kit builds diagrams and labels in code.
- **HeyGen Video 1, Wan 3.0 as clip backups:** clip cost isn't a pain point and Kling is already the backup. The text-to-video leaderboard scores clips with sound, which the kit strips. On the image-to-video board (what the kit does) Kling 4.0 ranks above Omni, but in the kit's own side-by-side test (above) the two looked the same to the viewer.
- **stable-ts** for word timing: archived May 30, 2026. Use WhisperX alignment or ctc-forced-aligner for that test.
- **All-in-one explainer makers** (NotebookLM video, Google Vids, Synthesia, HeyGen, Colossyan, InVideo, Pictory, Canva): no API, or less control than the kit (judged mostly from vendor pages, with little practitioner evidence).
- **Agent editors and other frameworks** (Descript's agent, video-use, Manim, DaVinci and Adobe MCPs, CapCut, claude-code-video-toolkit, n8n template pipelines): built for cutting recorded footage, maths, or mass channels.
- **Review-page products** (Frame.io, Wipster, Clapshot): another service for one reviewer. A local notes page is the simpler thing to try first.
- **Other transcription services** (ElevenLabs Scribe v3 tops the accuracy board): accuracy isn't the problem. Word timing is, and no board measures it.
- **ElevenLabs v4 / v4 Turbo** (Nov 29, 2026): ranked clearly above Gemini's voice on a public voice leaderboard (#2 to #3 against #7), but pricier. Planned, not supported yet. Revisit if a voice problem shows up that Gemini can't fix.
- **OpenAI's older voices** (tts-1, tts-1-hd, gpt-4o-mini-tts) are scheduled to shut down Jan 6, 2027.
- **Music alternatives** (ElevenLabs Music, Suno, Udio): Lyria stays.
