// The sample explainer: about 40 seconds on how this template turns a script into a video. Render it once to see the
// template work, then replace it with your own script, scene by scene (README.md, "Start a new video").
//
// Every scene start and cue comes from the spoken words (src/words.json, made by `vv.py words`), never from typed-in
// seconds, so a re-voiced narration re-times the whole video by itself. The sample's words.json and captions.json hold
// placeholder timings for the script below; there is no voice file yet, so the sample renders silent (VOICE = null).
//
// timeline.tsx does the timing: at()/start() give cue times, add() adds a scene, settle(END) holds any build that would
// flash (the picture trails the voice by up to 1.5 s) and prints a report; scenes crossfade.
// Check before rendering: npx remotion compositions src/index.ts --log=verbose | grep TIMING   (0 problems to go on)
import React from "react";
import * as S from "./scenes";
import { EndCard } from "./screens";
import { chapter } from "./progress";
import { Timeline, add, at, cue, settle, start } from "./timeline";

const VOICE: string | null = null;  // PLACEHOLDER: "voice.wav" once your take is in public/voice.wav
const AUDIO_END = 37.8;             // set to the take's length (vv.py words prints it)
const CARD = AUDIO_END + 1.5;       // the last screen holds 1.5 s after the last word, so the video doesn't end mid-thought
export const END = CARD + 4.0;      // the end card holds about 3 s, then the last second fades to black
// If the end card carries a name or a link, use CARD + 12.0 so it can be read.

// The narration line as a comment, then the scene(s) for it. Call at()/start() in the order the words are spoken: each
// one searches forward from the last match. Wrap computed build times in cue(), e.g. cue(t + 0.3).

// "This is a sample explainer. It shows how the template turns a script into a video."
add(0, <S.Title kicker="Sample explainer" title="From script to video" t={at("this")} sub="How this template works" subT={at("shows")} />, { opening: true });

// "First, you write the script in plain sentences, the way you would say them out loud."
const LINE1 = "Write it the way you would say it.";
const s1 = chapter("Write", start("first"));   // chapter() also lights "Write" in the progress strip from here
const t1 = at("write");
add(s1, <S.Typed kicker="The script" text={LINE1} hi="say it" t={t1} />);
cue(S.typedEnd(LINE1, t1));   // the typing ends here: the timing check holds the scene until this has been read

// "Next, a voice reads the script, and the kit notes the moment each word is spoken."
// "Then every scene starts on its word."
const LINE2 = "Every word gets a time stamp.";
const s2 = chapter("Voice", start("next"));
const t2 = at("voice");
add(s2, <S.Typed kicker="The voice" text={LINE2} hi="time stamp" t={t2} note="Each scene starts on its word." noteT={at("then")} />);
cue(S.typedEnd(LINE2, t2));

// "Script, voice, word times, video: that is the whole path."
// A diagram under the narration keeps the progress strip. { map: true } is only for cards with no voice.
// The first word is both the scene start and the first box, so take its time once: a second at("script") would find
// the next "script" in the narration instead.
const t4 = at("script");
add(chapter("Build", t4 - 0.12), <S.Flow kicker="The whole path" items={[
  { text: "Script", t: t4 },
  { text: "Voice", t: at("voice") },
  { text: "Word times", t: at("word times") },
  { text: "Video", t: at("video"), hi: true },
]} />);

// "Change a line, voice it again, and the scenes move with the words."
const LINE3 = "Re-voice a line and the scenes follow.";
const s3 = start("change");
const t3 = at("line");
add(s3, <S.Typed kicker="Changes" text={LINE3} hi="scenes follow" t={t3} />);
cue(S.typedEnd(LINE3, t3));

// "Now replace this sample with your own script."
add(start("now"), <S.Statement text="Your script goes here" sub="Replace this sample to start" t={at("replace")} subT={at("own")} />);

// End card: your logo (BRAND.logo in brand.ts) if you set one, and a line. Leave it out if your video doesn't want one.
add(CARD, <EndCard t={cue(CARD + 0.1)} line="Made with the explainer template" />, { map: true });

settle(END);
export const Explainer: React.FC = () => <Timeline end={END} voice={VOICE} />;
