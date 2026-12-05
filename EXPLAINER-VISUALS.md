# Explainer visuals: how to picture a narrated explainer

_From three research passes (learning science, practitioners, stock images) and from reviewing early cuts. Applies to "data videos": narrated explainers that use some numbers, technology and process, but aren't only about data._

## What this kind of video is

In the research it's a **data video**: "motion graphics combining visual and auditory stimuli to promote a data story" (Amini et al., CHI 2015). Professional ones average about 3 minutes, use about 6 charts, spend about half the runtime on graphics (mostly bar charts, pictographs, maps), and repeat key facts in a second form.

Honest limit: no study tests this exact format, and the newest studies find polish raises engagement more than learning. Design for clarity and engagement; your own reaction on watching the cut is the real test.

## The rules

1. **Let the voice carry the words.** No slides that restate the narration. On-screen text is a short label (2 to 6 words) next to the thing it names, or a number. Narration plus graphics beats narration plus the same text (Mayer, redundancy and modality principles; 16 of 16 tests).
2. **No pans on word slides.** Motion that carries no information is decoration and hurts (coherence principle; Caswell, Vox: "transitions mean nothing"). Slow pans are for photos and footage stills only.
3. **Show every number as a picture, built as it's said.** Start from empty axes, reveal each value when the narrator says it, about 1 second per move, highlight the one that matters, grey the rest (Knaflic; Heer & Robertson 2007; Live Charts 2023).
4. **Pick the chart by the comparison:**
   - two or a few values: horizontal bars from zero, labeled directly, rounded
   - part of a whole, or "30 of 50": a unit (waffle) chart of squares
   - a range or a drop ("errors down 40 to 60%"): a bar that shrinks to a shaded range, or a before/after slope
   - better/worse with no numbers in the script: up and down arrows, no invented values
   - a plan or process: one diagram that returns and builds (the recurring roadmap)
   - a line only for data with a natural order (time, steps); across unordered categories a line draws a trend that isn't there, so use bars
4b. **Color means something, and the same thing keeps its color.** One main color, one accent where the message is, gray for supporting detail; a person, group or product keeps one color on every slide and chart; no color scale on data that isn't a scale; no software default palettes.
5. **Repeat the key number once, in a second form**, instead of adding new facts (Amini 2015).
6. **Show it, then say what it means** ("look at this, then here's why it matters": Caswell; Sanderson).
7. **Toggle between graphics and real footage.** "You can't just do 10 minutes on a map" (Ellis, Vox). Footage makes the facts familiar; graphics explain them.
8. **Photos behind the few slides that need words**, darkened or blurred so the text reads (aim for 4.5:1 contrast), text kept short and off faces.
9. **Under 6 minutes**, one idea per picture change, conversational narration (Guo, Kim & Rubin 2014; personalization principle).
10. **Every number on screen comes from Claude's own build**, never from a generated image or video. AI video tools draw invented charts even when told not to.
11. **Footage only where the line names something you can see** (a tennis rally, a rider, a trampoline). A line whose point is something you can see gets a picture; not every filmable noun does. At most one new picture per sentence, each held about 3 s, because too many pictures distract. Revisit this after your next video. On one video, a method section built only from diagrams skipped "teach it to the team" and "practice on each other" until two AI stills of people fixed it (about 6 cents). For an abstract line ("we couldn't find a published answer"), use a built graphic or a short word slide, or keep the picture that's already on screen. Filler footage isn't bad, just not good, and gets cut: in one cut, neither the AI clip nor the stock clip of a laptop earned its place.

## Screens and diagrams: craft rules

Built into the template (`capture.tsx` for screenshots and PDF pages, `diagram.tsx` for process diagrams, `timeline.tsx`
checks), so a new video gets them by using those components:

1. **Nothing moves on a held screen.** Screenshots and diagrams hold dead still; the camera moves only on a cue (ease,
   about 1 s) to the part being talked about, then stops on whole pixels. A slow continuous push made fine lines,
   small text and outlines shimmer ("a slight shake or wobble"). Slow push-ins are for photos only (rule 2).
2. **Stay inside the safe area, and show only the part being talked about.** Everything sits inside the graphics-safe
   area (EBU R 95: 5% in from each edge, 96 x 54 px at 1080p; tech.ebu.ch/docs/r/r095.pdf); players draw title bars and
   controls at the edge (QuickTime's title bar covered an app's top row). A zoom shows only its view, as a window
   inside the safe area with soft edges where it cuts through the screen: showing the rest of the screenshot around
   the zoom put app text against the frame edge, cut mid-word.
3. **Highlights: solid outline plus spotlight, one at a time.** The rest of the screen dims; the outline is solid, not
   dashed (dashes crawl and shimmer). One at a time: a new highlight replaces the last (`keep: true` lets a list of
   separate items stay lit, and even then a touching one replaces it). Never a box inside or against a box; keep a
   highlight off neighbouring buttons and lines (12 px clear).
4. **Show the action a line names.** "Drop in an org chart" gets a file and pointer moving into the real drop area
   (`FileDrop`), drawn as the person's action; it never changes what the app shows. A static screen under an action
   line looked bland.
5. **A diagram must not look like a slide** ("lots of empty spaces, boxes ... a video of a bad slide"):
   - the whole diagram is on screen from its first appearance, parts not spoken yet as faint ghosts, each return
     lighting the next part (no column of boxes in one corner with the rest of the frame empty);
   - every card has an icon;
   - cards in a column are one fixed size, evenly spaced by `column()`, never hand-placed rows;
   - one connector style: elbow lines into a shared trunk, small arrowheads that end on the target's edge;
   - depth behind it: a blurred, darkened screenshot of the product under a gradient (`DiagramStage bg=`);
   - one part lit at a time: the part the voice is on (the latest cue), the rest plain or ghosted.
6. **Labels: no semicolons, no colon joints.** "you save it; keep it in Teams" read as AI-written. Short title plus at
   most one short sub-label. The layout check prints a LAYOUT line for any on-screen semicolon.
7. **A scene opens already framed.** Give the first view a cue at or before the scene start; zooming out to the whole
   screenshot and back in at every cut "feels jerky" (Gemini review of one cut).
8. **Show the state the voice describes.** When the line describes a change (a field set, a date updated), recapture the real after-state with a headless-Chrome script against the app (a few
   lines with puppeteer-core: open, click, screenshot at deviceScaleFactor 2). A label over the before-state was the one
   finding both reviewers called WRONG. The same scripts captured a toggle off and on from the same view, and a dialog
   the voice names.
9. **Look at a frame of every state before you call a cut done,** at full size, for edges, touching boxes and spacing: the
   layout check catches overflow, overlap and semicolons, not taste.

## Colour with a meaning, mock screens, returning states

From two reviewers on the first cut of a diagram-only explainer (no footage, no photos):

1. **When a video gives colours a meaning** (one colour per owner, say), the template's own colours can collide with it:
   a green "lit" outline, a progress strip with a green current chapter and blue finished ones, and blue card borders
   all read as "belongs to the blue owner". Then use white for "the part the voice is on", a neutral grey
   for borders of things that belong to no one, and white and grey in the strip. Light a part in its meaning colour
   when the line is about whose it is.
2. **Every piece of a mock screen's chrome is a claim:** breadcrumb, navigation path, page title, button names. Take
   it from the product's documentation or leave it out. A guessed breadcrumb put a screen under the wrong part of the
   product, and the frame reviewer caught it against the docs.
3. **A reused diagram state carries its labels into the next line.** Building scenes from a shared state object
   ("the diagram after scene 6", "the state after the first route") is the right pattern, but check every label against the new
   sentence. A sub-label true for one route stayed on screen while the voice described the other route. Both
   reviewers caught it.
4. **Draw container frames with `outline`, not `border`.** The layout check treats any bordered element as a box, so
   a frame drawn with a border is reported as overlapping every card inside it.
5. **A form or dialog in a mock screen:** fill it with generic values ("Item C", "Vendor 3") and give it about
   3 s. An empty form shown briefly registered as nothing (Gemini).
6. **The pointer stops at a button's edge,** not over its label.
7. **For a security or compliance audience, read every label as an assurance.** "Data stays in the region" was
   accurate for where files are stored, but a security reader could take it to cover where they are processed too.
   Word labels as narrowly as the source: what is on a list, when a control applies. Navigation can also differ from
   one organization's setup to another's (one reaches a page by its web address, not through the menu the docs show),
   so for a video made for one organization, keep a mock's breadcrumb to the page name.

## Built into the template

These are built into the template. Use them rather than rebuilding them:

1. **A "where we are" strip on every scene** (`progress.tsx`): chapters as dots on a line at the top left, the current
   one lit. It complements the big returning map between chapters; it doesn't replace it. Turn it on with
   `chapter("Name", start("..."))` at each chapter's first scene; scenes added with `{ map: true }` (cards with no voice:
   opening, part and end cards) or `{ opening: true }` hide it. A diagram under the narration keeps it: the timing check
   flags `{ map: true }` on any scene with narration, because the strip otherwise shows on some parts and not others.
   The layout check flags scene text in the top band while it shows.
2. **One fixed layout for feature screens** (`Feature` in `screens.tsx`): kicker, short headline, up to three points of
   a few words, an optional tag, then a **"why it matters" line** for this viewer behind an accent bar; the picture large
   on the right. A run of features then reads as one series, and every feature says why the viewer should care.
3. **Drawn-on captions** (`captions.tsx`) and **a quiet music bed** (`vv.py music`, EXPLAINER-PLAYBOOK "Music").
4. **An opening about the viewer's own situation** (EXPLAINER-PLAYBOOK, narration tells).

Avoid, and why:
- **Small screenshots.** App screenshots filling about a quarter of the frame can't be read on a phone or
  even a laptop. `Feature` gives the picture the right 55% of the frame, shows only the `crop` you give it, and prints a
  LAYOUT line when a screenshot is shrunk below 80% of its real size. For anything smaller, use `Capture`.
- **One background for the whole video.** Nearly three minutes on the same dark gradient is monotonous; keep photo chapter breaks.
- **A grid of tools talked through while only two of them are lit.** Light each one as it's named (diagram rule above).
- **A slow voice** (about 150 words a minute while talking) and **acronyms the voice guesses at** (it can read an
  acronym-heavy product name as words, or pause inside it). Run `vv.py names` and write acronyms as the voice should say them.
- **A fixed label on every frame** (a "draft" or confidentiality line). It takes space on every picture; put that note in
  the file name or the message that shares the video.

## Picture sources, by fit and cost

Prices are as checked in Oct to Dec 2026 and change; check the provider's pricing page before a batch.

| Need | Source | Cost and catch |
|---|---|---|
| Numbers, diagrams, process | Built in code (Remotion, animated; template in `templates/explainer-remotion/`) | Exact. Remotion is free for individuals; check its license terms before using it for a company (see EXPLAINER-PLAYBOOK.md) |
| The real thing (riding, the product, the place) | Real footage | Free; crop app interfaces; never name who's in it unless known |
| Mood and setting photos | Openverse API (no key) or Wikimedia Commons (no key; send a descriptive User-Agent) | Free; per-item Creative Commons, filter out NC/ND, credit the author in the video's notes |
| Backup photo source | Pixabay API (free key) | Key issued instantly on login (Oct 2026); store it in your Mac's Keychain with `vv.py set-key --pixabay` |
| (Paused) | Pexels API | New key issuance was paused (checked Nov 29, 2026) |
| Anything else | Gemini image generation (`vv.py still`) | Paid only: about 3 cents with gemini-nano-banana-2.1 (the one used), more with the larger image models; never for numbers |
| A few seconds of motion where there's no footage (people, places, hands), or to bring an AI still to life | `vv.py clip <still> "<prompt>" -o footage/ai-clips/<name>.mp4`: the still becomes the first frame. Default model Gemini Omni 1.2 Flash (about 62 cents per 6 s clip at 1080p, Oct 2026; clips up to 15 s); `--model kling` as the second try (needs a Runway key; Veo is gone) | Try one clip on one shot before any batch, and never resend a refused request (repeated refusals can suspend an account). Test results are in `NOTES.md`. Prompt: what moves, camera fixed or one slow move, "no text, no logos, no added people"; never mention a person who isn't in the still (a clip model added one). Small fast objects (a ball in play) come out wrong: show the moment between the action (players waiting between points), and remove the object from the still first (`vv.py still --edit`). Restrained motion beats busy clips. Look at a contact sheet of every clip: added people, physics, logos, text. Never for screens, numbers or words. People doing something (presenting to a room, rehearsing on a couch) worked well as stills (about 3 cents each): documentary photo, camera behind or beside the people so faces are turned away or soft |
| Motion stock footage | Pixabay video API via `vv.py stock` (free key, `/api/videos/`) | Visible moments only (rule 11). Works (Oct 2026 test: "laptop typing" gave 500 hits, 12-20 s clips, 720p-1440p). Some clips are tagged "ai generated"; skip those when real footage is the point. Same license as its photos |

**People scenes in a real place:** to put people in a real room (an office, a studio), edit a photo of that room:
`vv.py still "<add four colleagues at the long table ...; keep the room exactly as it is; no text, logos or screens>"
--edit <room photo>`. Generic AI offices looked like stock; editing a real photo of the room did not. Gemini review
still spotted AI-made legs on an 11-second hold: crop such a still above the table or hold it 3 to 4 s.

People in AI pictures: describe them the way you want them, and look at the pictures before they go in.

No footage library: screen recordings of the product or demo are the real footage; AI clips and stock fill the
people-and-places moments between them.

Google's image search can't be called from code by new users (Custom Search JSON API closed to new customers; ends Jan 1, 2027). Google Slides' "search the web" isn't in the Slides API.
