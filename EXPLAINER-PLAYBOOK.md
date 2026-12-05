# Explainer Playbook: code-built explainer videos

This is the default route for any explainer: a narrated video that walks someone through an idea, a plan, numbers or a process. It was worked out over five cuts of one real video, in two days, for under $10 of Google charges including the AI clip tests. Read it with `EXPLAINER-VISUALS.md` (the picture rules and where pictures come from). If you want slides turned into a video, also read `SLIDES-AND-VIDEO.md`.

## The idea in one paragraph

Claude writes and checks the narration, a voice model reads it, and Claude builds every picture in code (Remotion, a React video tool), using real footage, built charts and diagrams, and a few AI stills. Each scene is tied to the word that is spoken, not to a typed-in second, so a re-voiced line re-times the whole video by itself. Two kinds of reviewers check the result: Gemini watches and listens to the actual cut, and a second model reads the script and frames against the rules. Claude does the steps and runs the checks; you make the calls (taste, and anything the files can't settle). Setup (download, Node, the Google key) is in `SETUP.md`.

## The voice

Two voices work today:

- **Google Gemini Flash TTS** through `tools/vv.py voice`. Paid, about 5 cents per 4-minute take, going to about 11 cents from Jan 1, 2027. This is the voice the steps below were tuned on.
- **Kokoro**, free, runs on your Mac, through `tools/local_voice.py`. Nothing leaves your computer. It has no style prompt like Google's, so the notes below about `--style` do not apply: you set a voice name and a speed instead, and fix a name with Kokoro's markup (`[Name](/IPA/)`). Voice a section with it, then continue from step 4's join and clean-up as written.

ElevenLabs and other voices are planned, not working. Where a step says "re-voice", it means run whichever of the two voices you chose.

## What you do

1. Say what the video is about, who watches it, how long, and whether it is private.
2. Answer the questions Claude can't settle from the files (it marks them in the run's decisions log).
3. Watch each cut full screen, with sound, and react. That is the real test. Reviewers don't replace it.

## The steps

| # | Step | How | Done when |
|---|---|---|---|
| 1 | **Check the facts first** | Every number in the source gets a link to where it is published. Claude opens each link and confirms the number is there and current. Descriptions of how a product works are checked for accuracy, not for a published page: reword one only if a source contradicts it or it overpromises. Fix the source before writing anything. | No unsourced numbers left |
| 2 | **Write the run brief** | Audience, length, private or public, what must stay out, which footage exists, and captions: track only, or also drawn on the picture (ask if the request doesn't say). Save as `RUN-BRIEF.md`. If you won't review inputs, log every call Claude would have asked about in `DECISIONS-LOG.md` (step, what was decided, what would have been asked, how sure). | Brief saved |
| 3 | **Write the narration** | From the checked source, in plain speech to the named viewer ("you" is one real person). Quotes are word for word from the source. Then two independent reviewers: two Claude sub-agents with the two script briefs in `templates/review-briefs.md`, and a second model such as Codex whenever it is installed. In one run a Codex review caught four accuracy gaps (a free trial that ends sooner than the script implied, a limit that applies only to some users, a missing condition, an overbroad line) after three Claude passes had cleared the script. Fix what both flag, and look at what they split on yourself. **Then the AI-writing check on the final version, before you read it or it is voiced:** a fresh sub-agent with the "AI-writing tells" brief in `templates/review-briefs.md`, on the script as it will be voiced (lines added after the two reviews were never checked). Fix what it finds. If more than a line or two changed, run it once more on the new version and stop there: each pass finds smaller nits. | Script in `script/vN.md`, tells check clean |
| 4 | **Voice it** | **Under about 3 minutes, voice it in one pass.** On a 2:17 script the voice changed noticeably between separately voiced sections; one pass of the whole script fixed it and kept an even pace. Longer scripts: split at paragraph breaks into files of about 150 to 250 words (`voice/sections/s1.md`, `s2.md`, ...). With Google: `vv.py voice voice/sections/s1.md -o voice/sections/s1.wav --style "friendly"` for each (not "unhurried": see Traps). Then `vv.py join s1.wav s2.wav ... -o voice/<take>.wav` (0.6 s gaps), `vv.py clean-take`, and `vv.py check-take --script`. | Clean take, every line spoken |
| 5 | **Word timings** | If the video's code folder doesn't exist yet, make it now: copy `templates/explainer-remotion/` to it and run `npm install` (copying the template later would overwrite the word timings with the sample's). Then `vv.py words voice/<take>-clean.wav -o <code folder>/src/words.json`. Copy the take to `<code folder>/public/voice.wav`. **Then check the pace** from words.json: words per minute over the whole take, and how many pauses run over 1 s. Starting target (a starting point, your ear decides): about 185 to 195 words a minute overall (listening tests, Oct 2026: 155 was too slow, 183 "a little slow", 188 right for an explainer), sentence pauses about 0.7 s, section breaks about 1 s. If it is slower, find out whether the talking or the pauses are slow before fixing anything. `vv.py pace voice/<take>-clean.wav --words <code>/src/words.json` reports it and says what to do (slow while talking: re-voice with a plainer style; slow because of pauses: cap them). Check by ear too. For a diagram explainer that adds a label on most sentences, run `vv.py pauses` by default (0.5 s after sentences, 1 s before chapters, in real silences) and redo the words from its output: that kind of video felt slightly fast even at 180 words a minute, so the slower overall pace is expected there. | words.json matches the take length; pace checked |
| 6 | **Plan the pictures** | One line per sentence: what is on screen and why. First tag each sentence **visible** (it names people doing something, a place or a thing you could film: "practice on each other", "a tennis rally") or **abstract** (an idea, a number, a rule). A visible sentence gets real footage, a screen recording, stock or an AI still or clip when the visible thing is the point of the sentence, not for every noun that could be filmed ("your neighbors" mentioned in passing). At most one new picture per sentence; each holds at least about 3 seconds; consecutive visible mentions share one picture. This applies even inside a section that is otherwise diagrams: give it its own short scene and let the diagram pick up again after. Abstract sentences get a built graphic. Write the tag in the picture list, so a missing picture for a visible line is easy to spot. Use the rules in `EXPLAINER-VISUALS.md`: real footage of the actual thing, a built chart for every number, a returning diagram for a plan, a photo behind any slide that needs words. Pick footage by what it is (its labels, notes, file metadata), never by how it looks. Where you have no footage of a visible moment, try stock first: `vv.py stock "<the line>" --query "<what's in the shot>" -o footage/stock/<name>.mp4` (it only cuts clips that fit at 8 or better out of 10); then an AI clip. Abstract lines get a graphic, never filler footage. | Picture list in `DECISIONS-LOG.md` or the code comments |
| 7 | **Build it** | In the code folder from step 5, write `src/Video.tsx` scene by scene in narration order (the template has the pattern). Drawn-on captions (if the brief asks for them): `vv.py captions <code>/src/words.json -o cuts/captions.srt --script script/vN.md --audio voice/<take>-clean.wav --drawn <code folder>` writes `src/captions.json` before the render; the layout check then flags scene text in the bottom 170 px, where the captions sit. Run the timing check (`npx remotion compositions src/index.ts --log=verbose | grep TIMING`) and fix every PROBLEM line before rendering. Render test frames at cue points and look at them before the full render. Render with `--log=verbose` to the code folder's `out/` (`mkdir -p out` first if it isn't there) and collect the LAYOUT lines (text spilling out of its box or off the frame); fix each and re-render. Then copy to the project's `cuts/cutN.mp4`. | Timing check: 0 problems; LAYOUT: 0 lines; `cuts/cutN.mp4` |
| 8 | **Review the cut** | **First `vv.py check-cut cuts/cutN.mp4`** (empty or black screens, long still holds; look at its frame sheet and fix any screen that sits empty while the voice talks). **Always run a post-production drift and AI-writing check on the finished frames:** a Claude frame reviewer compares every on-screen label, chip, table cell and drawn caption against the sources and the brief, and checks the on-screen text for AI-writing tells, even when the Gemini pass is skipped. Two passes, in parallel: (a) `vv.py review cuts/cutN.mp4 --brief <brief> --with script/vN.md`, Gemini watching and listening (brief below); (b) a Claude sub-agent reading the script, a frame from every scene and the rules (frame-reviewer brief in `templates/review-briefs.md`). If Gemini is busy (HTTP 503 after its retries), don't wait: look at the cut with the frame review and the automatic checks, and retry Gemini later. **Picture vs words, on every cut you look at, previews included:** the frames checked cover the first second of every scene (the opener too), and for each photo or clip, who is shown matches the words over it: she or he, how many people, what they're doing. Look at a picture reused from another video before it goes in, never pick it by its file name (a placeholder named for a woman at a laptop showed a man on the phone while the voice said "she"). Merge into one list. Both flag it, fix it. One flags it, check it yourself before fixing (reviewers miscount and misread). Taste items go to you. | `cuts/review-cutN/MERGED.md` |
| 9 | **Fix, re-render, re-check** | Fix the agreed items. **An expert reviewer's "where does it say X?" is answered to the reviewer** (a reply with the page, and a row in the line check), not in the narration. Change the script only if the answer shows X is wrong. After any script change, rerun the viewer's-seat question (script reviewer B, item 7) on the changed lines. **Music:** when the brief asks for a bed, mix it last, on the final render (`vv.py music`), then count silences (`ffmpeg -i <cut> -af silencedetect=n=-70dB:d=0.4 -f null -`): 0 before you see it. A version once went out with none, because the handoff never mentioned music and no frame review can hear it. Re-voice only the sections with glitches, then redo the join, clean, check and step 5; the timeline re-times itself. Re-run `vv.py review` with a brief that names only what changed (the timestamps and what to look and listen for). | New cut, logged |
| 10 | **Log and share** | Captions: `vv.py captions <code>/src/words.json -o cuts/cutN.srt --script script/vN.md --audio voice/<take>-clean.wav --embed cuts/cutN.mp4` (writes .srt and .vtt and a separate "(captions)" copy of the cut; share the clean cut, because MP4 players like QuickTime switch an embedded caption track on when the file opens; drawn-on captions, when the brief asks for them, are already in the cut from step 7). Add a line to `VIDEO-VERSIONS.md` (what it is in plain words, what changed, why). Keep the code (`src/`, words.json) and a credits-and-source note next to the cut. Open the video with `open -a "QuickTime Player"`. **Chapter clips, on the cut you approve for sharing:** when it has two or more chapters, `vv.py chapters cuts/cutN.mp4 --code <code>` (add `--offset` for a title card joined in front) writes a clip per chapter with its own captions, for an email or a single slide where the whole video won't get watched. Not on working cuts. | You have watched it |

## The Gemini review brief (step 8)

This brief caught the most real problems. Change the audience line for each video.

> The video is a [private/public] explainer for [audience]. The attached script file is what the voice reads. Answer three things, with timestamps (m:ss):
> A. PICTURE MATCHES WORDS. Go scene by scene. For each picture change, does what's on screen match what the voice is saying at that moment? List only mismatches: WRONG (contradicts or confuses) or LOOSE (generic, could be tighter).
> B. VOICE. [The voice is one continuous take. / The voice is N sections joined at m:ss, m:ss.] Listen to the voice track: mispronunciations, robotic or sing-song cadence, pace that drifts, odd pauses, clicks, croaks, sudden tone or loudness changes, quotes that don't sound like quotes. Note differences from the script.
> C. AI SLOP. Anything in the pictures or voice that looks or sounds machine-made in a way a viewer would notice.
> For each item: timestamp, what you see or hear, REAL PROBLEM / MINOR / TASTE, and a one-line fix. If something is fine, don't mention it. End with two lines on the overall impression.

For a best-practice review (pacing, structure, chart choice), add `--with EXPLAINER-VISUALS.md` and ask for each rule: met or not, with a timestamp.

## Footage from existing videos (demos, recordings, webinars)

- **Find the moment with words, then look.** Transcribe the source (`whisper-cli ... -osrt`), search the transcript for the line you need, then make a frame strip of that stretch and check it. The video's title isn't enough: a demo titled for one feature spent a stretch on another feature's settings page. Pick each clip by the page title or breadcrumb visible in the frame.
- **Check every frame for sample data that reads as a real claim** (a fake report title, a customer-looking name, a dramatic number) and stop the clip before it.
- **Demo numbers stay on screen, never in the voice.** Product screenshots and demos are full of sample figures. The narration never quotes them.
- **Cut the clips into short files** (`ffmpeg -ss ... -t ... -an`) in `public/clips/`, so the build doesn't seek through long videos.
- **Check the rights.** Use footage you made or are allowed to use, and credit it in the credits note.

## Music

Music depends on how the video is watched, so the run brief says which. If it doesn't, ask.

- **Watched on people's own screens** (phone, computer, TV; YouTube, a shared link): a quiet music bed.
- **Played by you as part of a live talk:** no music. It also avoids depending on the room's sound system and the hand-back to you speaking. One video can need both versions: no music in the talk, music in the version posted online.

The level to start from, measured on a reference explainer and heard by Gemini: calm, no sharp drums, about 20 to 24 dB under the voice, steady (no ducking), fading out over the last second or two. It covers the gaps between scenes and the voice's breaths. Keep it out of the way where the narration explains something dense (a diagram walk-through, numbers): sparse, no melody hooks. One short loop for nearly three minutes got repetitive by about 2:00. Mix it in last, on the finished cut: `vv.py music cuts/cutN.mp4 <track> -o cuts/cutN-music.mp4` (24 dB under the voice by loudness; `--quieter 0:41-1:54` drops a dense stretch 4 dB more; a short track is looped with crossfades and flagged). The cut without music stays as the live-talk version.

Where the music comes from: **Google's music model, Lyria 3.5, on your Gemini key** (`vv.py bed "<what the video is about>" -o music/bed.mp3`, about 8 cents a track (Oct 2026), a new track for every video so nobody has heard it before). Google's terms say it doesn't claim ownership. They say nothing about YouTube's automatic copyright matching (Content ID), and every track carries Google's inaudible SynthID watermark. Backup: YouTube Audio Library tracks marked "Attribution not required" (no download API, so you fetch them by hand). If the video is for an employer, check their rules on AI-made music first.

**A standard bed for every video.** The kit doesn't ship a music track. New beds from `vv.py bed` default to a calm modern synth sound (soft arpeggio, airy pads, sub bass, no beat). Save one you like as `music/default-bed.mp3` in the kit folder, and `vv.py music <cut.mp4>` with no track uses it. No piano: in a blind test of four beds under the same 35 s of a video, the calm synth came first, two `--upbeat` tracks with a soft beat came second and third, and a piano bed came last ("old-fashioned, from a restaurant"). To look for a better bed, run `vv.py compare` on three candidates plus the standard one (about 25 cents).

What the research says: no study found music under narration helps people learn. The classic one (Moreno and Mayer, 2000) found it hurt, a meta-analysis found almost no effect, and one small study found no harm at a low level. The gain is in how engaging the video feels. Hence: quiet, instrumental, steady, quieter still under dense explaining. Accessibility guidance (WCAG) asks for speech at least 20 dB above background sound, and 24 dB under meets it.

## A picture library, not a pile

Pictures worth reusing (product screenshots, photos, icons) go into a library with an `INDEX.md`: where each one came from (for a screenshot: where in the app), what it shows, what line it is good for, its shape (full page, wide, short strip) and caveats (a banner to crop, demo data that repeats). The next video starts from the index instead of re-collecting. AI stills that could serve another video go into the library too, with the exact prompt, the source photo if it was an edit, and caveats (a visible face, a stray logo). Keep anything private or confidential out of a library you might reuse in a public video.

## Who checks what

Put each kind of problem with the checker that can actually see it. Anything that can be measured goes into an automatic check. Reviewers are for judgment.

| Checker | Catches | Can't catch |
|---|---|---|
| Automatic checks (`check-take`, the pace check, the timing and layout checks in `timeline.tsx`) | Unspoken lines, loudness, pace, builds that flash, scenes too short, hard cuts, text spilling out of its box or off the frame | Taste, meaning, things that fit but look unbalanced |
| Gemini (`vv.py review`) | Picture vs words in motion, voice glitches, AI slop. The only reviewer that hears the voice | Anything shorter than about half a second: it samples the video at 2 frames a second |
| A Claude sub-agent (frames + script + rules) | Rule breaks, on-screen text, drift from the sources. Give it one frame per fully built scene: the frames listed in the TIMING "layout check frames" line, not a frame every 3 s (that grid missed a 0.3 s flash and ran 1.5 s off) | Motion, sound |
| You | Taste; is it presentable | (You are the last check, not the first) |

**Your notes become checks.** When you flag something in a cut, fix it in the template or a check so it can't come back, then add a line to this table or the Traps. Don't just fix this one video. The goal is a presentable video of one idea, turned around fast, with you out of the loop as much as possible.

## What made the difference (keep doing these)

- **Pictures tied to words.** The word-timed timeline is what makes charts appear exactly as a number is said and clips change on the sentence. It also made two re-voices free: no manual re-timing.
- **Footage chosen by its labels.** When clips were picked by look, the reviewers found a clip of the wrong move under a line that named a move, and a clip that never showed the action it was meant to show. Picking by the footage's own spreadsheet labels fixed it. For a screen recording, the equivalent is the file name, the product area or the demo script.
- **Quotes exact and on the right picture.** A paraphrased quote in quotation marks is an error, and a quote shown over a different clip than the one it describes is a worse one.
- **Graphics can overclaim too.** Ticks on "what a tracker might catch" read as a promise. Question marks matched the words. Check on-screen marks the same way as words. On the slides route that check is a step of its own (`SLIDES-AND-VIDEO.md` 4b): claims written before the diagram is drawn, a fresh reviewer on the captured images, re-run when a slide changes.
- **Two reviewers of different kinds.** Claude and Codex both called the hook-question opening and the recap ending AI-sounding. Gemini was the only one that heard the voice glitches and saw picture mismatches in motion.
- **Sectioned voicing for long scripts.** A single 5-minute pass drifted slow toward the end. Sections of 150 to 250 words held an even pace, and a glitch means re-voicing one section, not the whole take. (For short scripts, one pass is better: see step 4.)
- **A decisions log** when you aren't reviewing inputs. It makes an automated run auditable and shows exactly which calls were guesses.

## Narration tells the reviewers caught (avoid from the start)

- Announcing the video itself: its length ("here's a two-minute look"), what it will cover, or anything else the player already shows. The first words are about the viewer's world.
- Opening on a question to the viewer ("What does X say about...?"). Start with how things are now, best when it is the viewer's own situation and why it matters to them now: "Your lease ends in March, and rents on your street went up 12 percent this year."
- A closing recap that repeats the plan in three balanced parts. End on the last real point.
- Maxims and filler transitions: "The only way to know is to measure." "That's why the plan starts with..." "That's where your reviews come in."
- Sweeping thesis lines ("it's the yardstick for every choice") where a plain statement of the problem works.
- A list of six items before the listener knows why they matter. Say fewer, or show them as chips while the voice moves on.
- Undefined terms ("same side") the ear can't look back for.
- Absolutes and marketing claims ("every cloud", "one click away", "money saved" when it is time valued in money): check each against the source and say what the source says. The accuracy reviewer's brief asks for this explicitly.
- Telling viewers to open or click a link. People can't click a link in a video that is played or shared as a file. Name the place and page instead, and use a QR code only to a public web page, never a share link.
- An ending with nowhere to go. End on a concrete next step the viewer can take ("try the sample first, then make one short video of your own"). A fix that loops back to the story like a bookend reads as a recap.
- Semicolons (on screen too; see `EXPLAINER-VISUALS.md`, "Screens and diagrams").
- The usual AI-writing patterns: "It doesn't X. It does Y.", fragments for drama, slogan endings.
- **Limits come once, after the value, as something the person keeps.** A last 30 seconds that is a bunch of negatives and then a weak positive makes people ask who would want this. Measure it: seconds spent on what it doesn't do against what it did. Check any limit against the rest of the video, because absolute claims ("every", "all of it", "didn't evaluate anyone") tend to collide with a later example. Never credit a line to someone from a transcript's speaker labels.

## Slides to video (an existing HTML walk-through, narrated)

Same steps as above, with these differences (the full slides route is in `SLIDES-AND-VIDEO.md`):

- **Pictures are the slides,** captured at 1920x1080 with headless Chrome from a copy of the page that hides the nav, scales the stage to fill the window and sets `*{animation:none}`. Nothing generated. In Remotion each scene is a full-frame `<Img>`. The timeline still gives word cues, crossfades and the timing check.
- **Build the answer as it is said.** A slide that shows a question and its answer side by side gives the answer away while the voice is still on the question (both reviewers flagged it). Capture one still per state by hiding parts with injected CSS (`visibility:hidden` on the pieces not yet spoken) and cue each state on its word.
- **Dim what the voice skips.** A slide with six cards where the voice covers two: capture a version with the others at 25% opacity.
- **One slide per sentence, at least 2 s each.** Three slides inside one sentence flashes. Split the sentence instead ("reads your profile. Then it reads your email and your calendar."). Put `<short pause>` between step sentences so each step slide holds.
- **Hard names:** a style note works with Google's voice. "Say the name Kowalski as koh-WALL-skee" fixed a dropped syllable (Gemini confirmed).
- **Fix the source page, not just the video,** when the frame reviewer finds a layout bug (an overlapping tag, say).
- **Setup steps get their own video.** Keep the "why" video short. The step-by-step belongs in a separate, pause-able one.
- **Open on a short real-looking clip, not the first slide.** A headline on a mostly empty page under the opening sentence read as bland. The fix that worked: one AI still turned into a 6-second clip under the first sentence (`vv.py still`, then `vv.py clip`, about $1.30 with one retry), with the title set in code over a dark gradient so the words are exact. Then a crossfade into the slides at the second sentence. Prompt for what is in the shot, with blank screens and "no text, no logos, no added people". The first clip had heavy steam drifting off a cup, so the second asked for only the thumb to move and "no steam, no smoke". Check a one-frame-per-second strip of every clip.
- **The caption track is never on by default.** MP4 switches its first caption track on, so QuickTime showed captions on open. `vv.py captions --embed` writes a separate "(captions)" copy. Share the clean cut and upload the .srt where a player needs it. Captions drawn on the picture are a separate choice (see step 7).
- **Remake once, after the slides are final.** If the slides change after an audit, the video is stale. Hold voicing and captions until the slides are settled. The word-cued build makes a remake about an hour.

## Costs (Gemini key, paid tier; prices checked Oct to Dec 2026, see each line)

If a `vv.py` call fails with "model not found", list the current models (`GET /v1beta/models` with the key) and update the model name at the top of the commands in `vv.py`.

- AI still (`vv.py still`, gemini-nano-banana-2.1): about 3 cents each (Oct 2026).
- AI clip (`vv.py clip`, default model Gemini Omni 1.2 Flash): about 62 cents per 6-second clip at 1080p (Oct 2026).
- Gemini review of a 5-minute cut (`vv.py review`, gemini-4-argon): about 15 to 20 cents (Oct 2026).
- Voice (Google): about 5 cents per 4-minute take, about 11 cents from Jan 1, 2027 (checked Dec 2026). Kokoro is free.
- Music track (`vv.py bed`): about 8 cents (Oct 2026).
- A whole five-minute video (five cuts, about ten stills, three reviews, two re-voices, no AI clips): roughly $1 to $2 (Oct 2026), and the Google Cloud billing page has the exact figure. A safe way to start: prepay $5, turn auto-reload off, and set a $10 budget alert.

If the key runs out of prepaid credit mid-project, `vv.py` says so (HTTP 402). Top up in Google AI Studio (see `SETUP.md`), and meanwhile use the Claude frame review and your ears.

## Traps (so you don't hit them again)

The ones that cost the most time. Smaller ones, with the details behind them, are in `NOTES.md` (optional), along with the tools looked at and not adopted.

- **Gemini didn't hear the sound** in a video upload on the first review. It reviewed pictures only. `vv.py review` sends the voice track as its own file, which fixed it. Check that the review quotes the narration.
- **Reviewers are sometimes wrong** ("28 thumbnails" when there are 30; a low landing called a fall). On a one-pass take Gemini reported "artifacts where takes were joined" and a doubled phrase that two whisper models didn't hear; the take had no joins. Say in the review brief whether the voice is one continuous take, and check every claim (on the audio, for voice claims) before fixing it. Whisper models also disagree on short words ("him"/"them"): before re-voicing a suspected misread, transcribe the spot with two models (base and large). If they disagree, it is probably transcription, and Gemini's listen or your ear decides.
- **AI pictures invent numbers and can look like glossy stock.** AI video tools draw invented charts and figures even when told "no charts", so never use a generated picture for anything with a number in it. Next to real footage, AI stills can look "glossy AI stock": prompt for "documentary photograph, natural colors, slight film grain; no text, letters, numbers, logos or visible faces", look at each one for hands, text and logos, and use few of them. Real footage and built charts carry an explainer.
- **Cue order matters.** `at("phrase")` searches forward from the last match, so cues must be called in the order the words are spoken. "cue not found after word N" means one is out of order or misspelled versus the transcript.
- **Layout breaks quietly:** a label wrapping ("+5 pts" on two lines), a box overflowing, small text too dim. Render still frames at cue points (`npx remotion still src/index.ts Explainer out/test.png --frame=N`) and look before the full render. The layout check runs during `npx remotion render` only, not `remotion still`: to test one scene, use `render --frames=N-M --log=verbose`.
- **Node must work first.** Remotion needs a working Node and `npm install` (`SETUP.md` installs it). If `node` fails, reinstall it with the installer from nodejs.org. If npm fails on its cache, point `npm_config_cache` at a scratch folder.
- **Voice style changes the speech itself.** A take voiced with "friendly, unhurried pace" ran 138 words a minute with normal pauses, so the speech itself was slow. Re-voiced with "friendly": 167. "friendly, brisk conversational pace" read at 180 and 174 in two takes, every line spoken, no change in voice. Start with "friendly", try the brisk style when the pace check says slow while talking, voice two takes in parallel and compare.
- **A section take sometimes comes back broken** (3 of 14 in one run, about 100 s for a 60 s section). `vv.py voice` warns under 140 words a minute. Voice each section twice in parallel and keep the take that passes `check-take` and sits nearest the target pace.
- **Names and acronyms.** Italic lines in the script are skipped, so a "Say X as Y" note written there never reaches the voice: put every name note in `--style`. Style notes aren't always followed either: a company name the voice mispronounces may come out two different ways in one take. Next, respell it in the voice section files only (not the script, which feeds the captions), for example "AK-will-uh" for Aquila, and check by ear or with Gemini. Acronyms the same way: a note asking for letters ("say FTP as F-T-P") was ignored, and "F. T. P." in the voice copy was too; phonetic spelling in the voice copy ("eff-tee-pee") worked. Whisper may then write the acronym differently, so check the caption files against the script and fix them by hand. Run `vv.py names` on every script to list the risky words first.
- **Slurred words get past every check.** Twice in one take the voice slurred a word ("ashistant" for "assistant", and two words run together). The take check passed both, whisper wrote the right words, and its confidence for a slurred word sat inside the range of clean brand names, so no threshold catches them. Only listening catches these, so listen to the first cut with that in mind. To fix one sentence: re-voice just that line with `vv.py voice --line` a few times (under a cent), splice the best take in between the pauses on either side, padded with silence to the original length so no later word moves, run `clean-take` again, then fix that sentence's words.json entries and captions by hand (running `words` again loses hand fixes).
- **A negation can blur into its opposite:** "isn't on the list" came out close enough to "is on" that Gemini and the small whisper model heard it that way (the large model heard "isn't"). That flips the meaning. After `check-take`, transcribe each negated phrase (isn't, doesn't, can't, not, never) with two models. If either hears the positive, listen, and re-voice if it is ambiguous.

## Remotion's license

Remotion is free for individuals, non-profit organizations and for-profit companies with up to 3 employees. A larger for-profit company needs a company license, counted by the company's total headcount even if one person uses it. The cheapest is a Creator seat, $25 a month per person who writes the code, including through an AI coding tool (remotion.dev/docs/license and /docs/license/faq, checked Oct 17, 2026; the non-profit clause from Remotion's LICENSE.md, checked Dec 2, 2026). The free license also covers anyone evaluating whether Remotion is a good fit who is not yet using it commercially (Remotion's LICENSE.md, checked Oct 18, 2026). Read the current terms before you use the kit for a business. Government bodies, schools and universities need Remotion's written permission to use the free license (remotion.dev/docs/license/faq, checked Dec 5, 2026). Keep any video made for an employer inside that employer's rules about AI tools, data and software.

## Videos for an employer or for anything confidential

Everything below sends something to an outside service, so check it first:

- **Step 1 (fact check) and step 6 (stock search):** web searches and photo-site queries carry the search terms outside. Use public wording only (the published topic, never private details).
- **Step 3 (second reviewer):** a second-vendor model such as Codex receives the script.
- **Step 4 (voice):** Google receives the script. Kokoro keeps it on your Mac.
- **Steps 6 to 7 (AI stills):** each `vv.py still` prompt goes to Google.
- **Steps 8 and 9 (Gemini reviews):** the whole cut goes to Google, meaning every on-screen label, chart and piece of footage, plus the script and anything passed with `--with`. Check the cut's text and footage before each `vv.py review`, including the short re-checks. If a cut shouldn't go to Google, skip the Gemini pass and use the Claude frame review only.
- **Footage:** before using a screen recording or demo, point out people's and companies' names, internal web addresses, notifications, user names and anything that looks internal, and crop or blur them or rebuild the screen as a diagram.
- **If Node is blocked** on a managed computer, the fallback is `vv.py build` (an ffmpeg edit list) with stills, AI clips and chart images. Charts then can't build on the spoken word.
