# Slides and video from one source

Goal: slides and video with as little friction as possible. One HTML deck is the source for both.

## The idea

One HTML deck holds everything: each slide's layout, its build steps, the words to be spoken (notes) and the spoken word
where each part should appear (cue). From that one file come the slides for presenting live and the video. When a slide
changes, the video is remade from the deck: check, capture, re-voice only what changed, render. Nothing is drawn twice.

Template: `templates/slides-html/deck.html` (one file, no build step; README next to it). Setup (Node, Chrome, the Google key) is in `SETUP.md`.

## The steps

| # | Step | How | Done when |
|---|---|---|---|
| 1 | **Brief** | The ONE thing the viewer must take away, who the viewer is, length. Write it in `RUN-BRIEF.md`. Decisions Claude makes without asking go in `DECISIONS-LOG.md`. | Brief saved |
| 2 | **Outline** | In narration order: one idea per slide; for the video, one slide (or build step) per sentence. Tag each sentence *visible* (people doing something, a place, a thing) or *abstract*. A visible moment that's the point of the sentence gets a photo slide; abstract ones get a built slide. | Outline in the brief |
| 3 | **Build the deck** | Copy the template into the project. Pick layouts (title, statement, points, cards, split, steps, photo, quote, end). Put the narration in each slide's `<aside class="notes">`; mark build steps with `data-step` (`data-reveal="ghost"` on a process slide shows the coming steps faintly), spotlight with `data-focus`, and the spoken cue word with `data-cue`. Give each build step its own sentence or clause; fragments ("Deck. Script. Voice.") flash past and the timing check stops the build. Type rules below. **Before drawing any diagram, chart or labelled picture, write its claims down** in `DIAGRAM-CLAIMS.md` next to the brief: for each build step, the sentence being spoken, each arrow, label or highlight that appears, and the brief line that supports it. That list is what the picture check (step 4b) holds the slides to. | Deck opens and steps through; claims written for every diagram |
| 3b | **Make the video code folder** | Before anything is captured into it: `cp -R templates/explainer-remotion <video code folder>`, `npm install` inside it, then copy `src/Video.from-slides.tsx` over `src/Video.tsx`. Steps 4 to 6 write the captures, the state list, the word timings and the voice into this folder; copying the template after them would overwrite those with the sample's files. | The code folder exists and `npm install` finished |
| 4 | **Check and capture** | `vv.py slides <deck.html> --code <video code folder>`: runs the layout check on every slide state (text off the slide, overflowing its box, or overlapping other text or another box) and the AI-tells check on every slide (type rules below); stops on a problem; captures each state at 1920x1080 into `public/slides/`, writes `src/states.json` and the narration as `script.md` next to the deck. About 30 s for 20 states. Look at the captures; the deck is a deliverable on its own. | 0 problems; you are happy with the deck |
| 4b | **Picture check** | A fresh reviewer (never the session that built the slides) gets the captured images in `public/slides/`, the notes, `DIAGRAM-CLAIMS.md` and the brief, with the picture-reviewer brief in `templates/review-briefs.md`. For every state: does the picture show what the sentence says, and nothing the brief doesn't support (an arrow joining the wrong boxes, a label that adds a claim, a tick that promises)? Fix the deck, re-capture, then mark the slides reviewed: `vv.py slides <deck> --code <code> --reviewed`. Every later `vv.py slides` run lists the slides changed since then. | 0 findings; `vv.py slides` says every slide is reviewed |
| 5 | **Script = the notes** | `script.md` from step 4. Two script reviews in parallel (`templates/review-briefs.md`); fix both-flagged items in the deck's notes, not in a separate file, so the deck stays the source. You approve the words before voicing. | You approve the words |
| 6 | **Voice** | First `vv.py names script.md`: names, acronyms and abbreviations the voice may get wrong; add a style note for each that needs it ("Say Kowalski as koh-WALL-skee"). Then as `EXPLAINER-PLAYBOOK.md` steps 4 and 5: under about 3 minutes, one pass of the whole script; longer scripts in sections of 150 to 250 words, joined. `--style "friendly"`, clean, `check-take`, `vv.py words ... -o <code>/src/words.json` (it finds and fills stretches the first transcription pass skipped), copy the take to `<code>/public/voice.wav`, `vv.py pace` (target about 185 to 195 words a minute overall; it says whether the talking or the pauses are slow). | Clean take, pace OK |
| 7 | **Re-capture if the deck changed** | If you edited the deck after step 4 (fixes from the script review or the names check), run step 4's `vv.py slides` again so the captures and `src/states.json` match the deck, and run the picture check (4b) on any slide it lists as changed. Cue words that are still spoken keep their timing. | Captures match the deck |
| 8 | **Build the video** | In the code folder from step 3b, set `AUDIO_END` in `src/Video.tsx`. `addSlides()` makes one scene per state, cued on its `data-cue` word (or the slide's first spoken word); no hand-written scene list. Build steps count as steps (1.2 s minimum) rather than new scenes (2 s). Opening (in the starter by default; the timing check stops a video that starts on a slide): a short clip or a photo under the first sentence, shown with `Opening` from `screens.tsx` with the title slide's headline set over it, then `addSlides({ from: 2 })`. Free: a photo you took, or an Openverse photo credited in the video's notes, as `Opening still=` (it gets a slow push-in). Paid: `vv.py still` then `vv.py clip` for a 6-second moment from the topic (no text or logos; about 3 cents for the still plus about 62 cents for the clip, Oct 2026 prices), as `Opening clip=`. TIMING and LAYOUT checks must show 0 problems. | `cuts/cutN.mp4` |
| 9 | **Review and deliver** | Gemini review plus the frame reviewer (step 8 of the explainer playbook); fix what both flag. `vv.py captions ... --embed` (clean cut plus a "(captions)" copy). Drawn-on captions, if you want them, go in before the render in step 8: `vv.py captions ... --drawn <code folder>`. Log in `VIDEO-VERSIONS.md`, then watch the cut in QuickTime. | You have watched it |
| 10 | **When the slides change** | Edit the deck (and `DIAGRAM-CLAIMS.md` first, if a diagram changes), re-run step 4 (check and capture), re-run the picture check (4b) on the slides it lists as changed, re-voice only the sections whose notes changed (or the whole take, if it was voiced in one pass), re-run `words`, render. A cut whose slides aren't all reviewed isn't shown as final. Remake once after the slides are final, not after every tweak. | New cut logged |

## Type and layout rules for decks

These come from slide-design guidance and make decks read better:

- Sentence case. Nothing above the headline except on the title slide (the event, the date); a small line over a
  headline is the most common sign of an AI-made slide.
- The headline is the slide's conclusion, as a plain sentence a viewer could repeat. No formula: no "Topic: punchline",
  no dash twist ("Costs are rising, but not where you think").
- The takeaway goes in the headline. A separate takeaway line or bottom banner is the exception, used only when it adds
  what the slide doesn't already show (where the next slide goes, or a point in the data that isn't obvious and isn't
  the headline); a bottom banner is one of the strongest signs of an AI-made slide.
- Left aligned. No right-aligned text.
- Two-tone headline: the first part in the accent color, then white (`<h1><em>first part</em>second part</h1>`); never
  the other way round; whole lines only; only when the headline is the point of the slide.
- Highlight with bold, not colored words inside body text.
- Photo behind text: the template darkens it (black layer at 60%); keep the headline off the photo's focal point.
- One idea per slide; the fewest words that carry it. The voice carries the rest (narration plus a short label beats
  narration plus the same sentence on screen).
- An answer appears only when it's spoken (`data-step`); what the voice skips is dimmed (`data-focus`).
- Boxes grow with their text (`min-height`, never a fixed `height`); cards in a row stretch to equal height.
- No box with one colored edge, and no row of three by habit: use as many cards as there are ideas.
- The deck check flags the mechanical AI tells (a colon or spaced dash in a headline; text above the headline;
  "pivotal", "a testament to", "plays a critical role", "not X, it's Y" on screen). The picture reviewer looks for the
  rest.

## Rules already learned (don't repeat these mistakes)

All in `EXPLAINER-PLAYBOOK.md`: "Slides to video" (build answers as spoken, dim what's skipped, one slide per sentence,
hard names, fix the source page, setup steps get their own video, open on a short clip, caption track off by default
with drawn-on captions as an option, remake once), "Who checks what" (automatic checks first; Gemini for motion and
voice; a fresh reviewer for the rules; you last), "Narration tells" (never announce the video's length or contents), and
the Traps.

## Proven end to end

The template's sample deck went to a finished 67-second video with these commands and no hand-written scenes: capture
about 30 s, voice about 30 s, render about a minute, 0 timing and 0 layout problems. The run found and fixed four
problems, now in the kit: fragment narration for build steps (the timing check stopped it), a skipped last line in the
word timings (now filled automatically), wrong advice from `vv.py pace` when many short pauses were the cause, and a
process slide sitting empty during its first sentence (`data-reveal="ghost"`).

## Lessons from a second deck

- **Diagrams are claims; check them as pictures.** A flow diagram added after the accuracy review drew a two-way exchange
  between the wrong pair of boxes. Nothing caught it: there was no written list of what each arrow meant, the accuracy
  review had run before the diagram existed, and a text review of the HTML can't see which boxes an arrow joins. Hence
  the claims list (step 3), the picture check by a fresh reviewer on the captured images (step 4b), and `vv.py slides`
  listing slides changed since review.
- **Picture-check rounds: when to stop, and what conflicting asks mean.** The first run of step 4b took four
  rounds. Stop when a round finds nothing that contradicts the source; write the remaining [Guessing] items in the
  decisions log as known trade-offs. When two reviewers ask for opposite fixes (label on the line, label off it), the
  drawing is the problem: simplify it. Two lines between the same two boxes read as two arrows; to show a two-way
  link, give the one line a second head. Draw every faint line before the lit ones, or a faint copy can cover a lit
  line.
- **Photos behind a headline: make the subject big and keep it off the headline side.** The template darkens photo
  slides 60%, which swallows a small subject (a stain on one ceiling tile read as an empty room to both reviewers);
  prompt for the thing itself as the subject, in the first words. If the subject lands on the headline side and the
  picture has no text in it, mirror it (`ffmpeg -vf hflip`).
- **Keep the shipped cut rebuildable.** Before changing a deck that produced a shared cut, copy the deck, `src/`,
  the slides, the voice take and the claims list to `cuts/cutN-source/`. A follow-up request (a variant without some
  names, a fix) then never risks the version people already have.
- **Overlaps are checked.** A diagram built from absolutely placed boxes and labels passed an older check while
  labels sat on top of boxes. The deck check now also flags text on top of other text, and text sitting on a box it
  doesn't belong to (a box drawn twice in the same place, dim under lit, counts as one).
- **Photo slides push in.** A held photo slide was a frozen frame; `slides.tsx` gives photo-layout slides a slow 4%
  push that carries across their build steps. Deck states include the slide's layout for this.
- **A slideshow with a voice still needs pictures of the thing.** Text-box slides alone read as a slideshow. What
  fixed it without fluff: one diagram that returns on each slide where the story moves (the same boxes, each case
  lighting its own path), plus a photo only where a sentence names something you can see.
- **Cue words: use a stem when the ending may be dropped.** Cue matching is "starts with", and the transcription heard
  "plan maintenance" for "planned maintenance"; `data-cue="plan"` matches both.
- **Clip prompts: say what must not happen to the scene.** Asked for plant leaves stirring "in moving air", the clip
  model dropped a sprig of leaves out of an open ceiling panel. "Keep the room exactly as it is... Nothing enters, leaves
  or falls" fixed it on the next try.

## Not built yet

- A deck from a brief: Claude still writes the deck by hand from the template. A starter that turns an outline into
  slides with layouts, steps, notes and cues would be next.
