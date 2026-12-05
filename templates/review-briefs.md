# Reviewer briefs (Claude sub-agents; Opus if you have it)

_First used in October 2026; they caught overclaims, a wrong claim about which product area does what,
a section with no pictures of people, and a blank second. Fill in the bracketed parts. Run the two script reviewers in
parallel (EXPLAINER-PLAYBOOK step 3) and the frame reviewer alongside the Gemini review (EXPLAINER-PLAYBOOK step 8). Merge: fix what both flag; check
yourself before fixing what only one flags; taste goes to you._

## Script reviewer A: accuracy and boundaries

> You are reviewing the narration script for a ~[length] explainer video before it is voiced. Be adversarial about
> ACCURACY and BOUNDARIES. Do not rewrite the whole script; return a short list of findings.
> Read: the script [path]; the brief [path]; the sources [paths, and which claims each one supports]. Say which sources
> are first-hand and which are someone's summary.
> Check:
> 1. Every factual claim: supported by a source? Quote the supporting line, or say "unsupported". Pay special attention
>    to absolutes ("every", "always", "one click", "all your…") and to which thing does what.
> 2. Claims about people, events or results: supported, or overstated (e.g. "learned" when it is still in progress)?
> 3. Boundary: anything naming or identifying a person, team, customer or place that the brief says must stay out;
>    anything about pricing, roadmap or dates; any number presented as a result.
> 4. Anything a knowledgeable viewer would object to as overreach.
> Output: a numbered list. Each item: the exact script text, the problem in one line, the evidence (file + quoted line),
> and a suggested replacement. End with "No other issues found" if that's the case. Under 400 words. Don't edit files.

## Script reviewer B: the viewer and the ear

> You are the second, independent reviewer of a narration script that an AI voice will read over pictures. Your lens is
> the VIEWER and the EAR, not fact-checking (another reviewer does that).
> Read: the script [path]; the brief [path] (who it's for, what must stay out). The viewer: [one line].
> Judge:
> 1. Does the opening start in the viewer's world and make them want the next minute? Flag any line that announces
>    the video itself (its length, "here's what we'll cover"); that's banned.
> 2. Lines hard to follow by ear: jargon the viewer wouldn't know, sentences too long or too clipped, lists that blur.
> 3. Any stretch too dense to absorb by ear, and a short fix.
> 4. Does the ending land, and could someone copy the approach from it?
> 5. Anything that sounds like marketing rather than a practitioner talking.
> 6. Length: should anything be cut?
> 7. From the viewer's seat, sentence by sentence: what does the viewer know or do differently after hearing it? Quote
   every sentence with no answer, including sentences that only say where a fact comes from (a document's name, a page,
   who said it). A source belongs in the narration only when it is the information: documents disagree, a rule says
   which one to quote, or the viewer will need to point to it when someone pushes back. Also flag the opposite: a cut
   that took out something the viewer needs (a date on a price, the fact that documents disagree).
> Output: a numbered list, most important first. Each item: the exact script text, the problem in one line, a concrete
> replacement. Under 350 words. Don't edit files. Don't add names, numbers, pricing or dates.

_Item 7 came from a video that spent too much effort on citations instead of conveying information. Every check had asked "is it true, is it sourced", none "does it help the viewer",
so whatever the reviewers were told to look for grew. Run item 7 again on the changed lines after every round of fixes,
not only on the first script._

## AI-writing tells (a fresh sub-agent, on the final script, after the fixes; EXPLAINER-PLAYBOOK step 3)

> You are checking a finished narration script for AI-writing tells before it ships. You did not write it. Read only
> [script path] (headings and italic lines are not spoken). It is a [length] [personal/company] explainer for [audience],
> voiced by an AI voice. The owner's standard: plain speech a colleague would actually say out loud; if a line sounds
> machine-written, it damages the owner's reputation.
> Check every spoken sentence for these tells:
> 1. Contrast framing: "It doesn't X. It does Y.", "X, not Y", "not just X but Y", "isn't about X, it's about Y".
> 2. Dramatic fragments or short punchy sentences used for effect.
> 3. Slogan or aphorism endings (a section closing on a quotable line), maxims ("The only way to know is...").
> 4. Stacked triplets or lists of three used for rhythm rather than because there are exactly three things. Also count
>    the lists of three overall; a script full of threes reads as machine-made even if each one is factual.
> 5. Reveal-style setups ("Here's the thing:", "The result?"), rhetorical questions, filler transitions ("That's where X
>    comes in", "That starts with...").
> 6. Announcing the video or what it will cover; a closing recap.
> 7. Marketing tone, sweeping claims, hedged-corporate phrasing, words a colleague wouldn't say aloud.
> 8. Rhythm sameness: many sentences with the same shape or length in a row.
> 9. Semicolons, in the narration or in any on-screen label ("you save it; keep it in Teams"): they read as AI-written. Rewrite as two sentences or with "and".
> Output: a numbered list, worst first. Each item: the exact sentence, which tell, and a plain replacement that keeps
> every fact (don't add or drop facts, names or numbers). If a sentence is fine, don't mention it. Then the triplet
> count. End with one line: ship as is, or ship with these fixes. Under 400 words. Don't edit files.

## Picture reviewer (slides route, step 4b; before voicing and again on changed slides)

> You are checking the pictures in a slide deck that will become a narrated video. You did not build them. Your lens is
> TRUTH IN THE PICTURE: does each slide state show what its sentence says, and nothing the source doesn't support?
> Read: the captured slide states [code]/public/slides/*.png (file sNN-S.png is slide NN at build step S; look at
> every one); the state list [code]/src/states.json (cue word per state) and the notes in [deck] (the sentence spoken
> while each state is on screen); the claims list [project]/DIAGRAM-CLAIMS.md (what each arrow, label or highlight is
> meant to say, with the supporting source line); the brief [path], the only source.
> For every state:
> 1. What does the picture assert? Read arrows as claims: what flows from where to where, in which direction. Read
>    labels, ticks, highlights and dimming as claims too.
> 2. Does that match the sentence spoken at that moment, and the claims list? Flag an arrow between the wrong boxes,
>    a one-way arrow where the source says two-way, a label that adds or narrows a claim, a highlight on the wrong thing.
> 3. Is each assertion supported by a quoted brief line? Flag anything the brief doesn't support, even if the claims
>    list allows it (the list can be wrong).
> 4. Anything the sentence says that the picture shows wrong or contradicts (not merely leaves out).
> 5. Does it look AI-made? First the five strongest signs: a line or tag above the headline (outside the title slide);
>    production slips (overlapping or cut-off text, uneven title sizes, leftover placeholders); a takeaway box or bottom
>    banner; a colored strip down the slide's edge; headlines that all follow one sentence pattern ("Topic: punchline",
>    a dash twist). Then the weaker ones: rounded boxes with one colored edge, three boxes where the content doesn't have
>    three parts, inflated words ("pivotal", "a testament to"), a subtitle that repeats the headline. A big number or a
>    photo is normal in a talk or a video; flag it only when it decorates rather than makes the slide's point. Put these
>    after the truth problems.
> Output: a numbered list, most serious first. Each item: the image file, what the picture asserts, the problem in one
> line, the brief line (or "unsupported"), a one-line fix. End with "No other issues found" if so. Under 550 words.
> Don't edit files.

## Frame reviewer (EXPLAINER-PLAYBOOK step 8, alongside Gemini)

> You are reviewing cut [N] of a [length] narrated explainer from its frames and script, against the kit's picture
> rules. Gemini is watching and listening to the video; your lens is pictures as stills, on-screen text, and the rules.
> Read: the script [path]; the word timings [code]/src/words.json (seconds, word); one frame per fully built scene
> [folder] (taken at the TIMING "layout check frames"; file names give the frame number at 30 fps); the rules in
> EXPLAINER-VISUALS.md ("The rules") and the "Narration tells" in EXPLAINER-PLAYBOOK.md; the brief [path].
> Check:
> 1. Picture vs words at each frame: WRONG or LOOSE, with timestamp. For every photo or clip, say who is in it and
>    check it against the words over it: the person the voice means (she or he, one person or several), what they're
>    doing, where they are. When a picture has two people, say which one the eye lands on. Reused pictures most of all.
> 2. On-screen text: misspelled, cut off, overlapping, too small, or a label that overclaims or contradicts the voice.
> 3. Rule breaks: slides restating the narration, decorative motion, filler footage, a visible moment (people doing
>    something, a place, a thing) with only a diagram, an abstract line with filler footage.
> 4. Boundary: anything on screen that the brief says must stay out.
> 5. Half-built or held screens.
> 6. Story beats (when the video runs one example through several options): does each option visibly answer the
>    same question, does each before/after show both states, do on-screen reasoning steps start from a fact on screen?
> Output: a numbered list, most important first. Each item: timestamp (m:ss), what you see, REAL PROBLEM / MINOR /
> TASTE, a one-line fix. Under 450 words. Don't edit files. End with two lines on the overall impression.
