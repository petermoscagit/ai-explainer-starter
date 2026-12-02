// Starter for a video made from a deck (SLIDES-AND-VIDEO.md). Copy over Video.tsx.
// 1. vv.py slides <deck.html> --code <this folder>        (captures, src/states.json, script.md next to the deck)
// 2. voice script.md in sections, join, clean, `vv.py words … -o src/words.json`, copy the take to public/voice.wav
// 3. set AUDIO_END, check: npx remotion compositions src/index.ts --log=verbose | grep TIMING   (0 problems to go on)
import React from "react";
import { Timeline, add, settle } from "./timeline";
import { addSlides } from "./slides";
import { Opening } from "./screens";

const AUDIO_END = 2.0;            // the take's length (vv.py words prints it)
export const END = AUDIO_END + 1.2;

// Opening under the first sentence instead of the title slide (the timing check stops a video that starts on a slide).
// Make the clip first: vv.py still "<a moment from the topic; no text or logos>" -o public/clips/opening-still.png, then
// vv.py clip public/clips/opening-still.png "<only the hands move; camera fixed; no text, no logos, no added people>" -o public/clips/opening.mp4
add(0, <Opening clip="clips/opening.mp4" kicker="Kicker line" title="The title slide's headline" />, { opening: true });
addSlides({ from: 2 });
// Optional: an EndCard from screens.tsx after AUDIO_END (see the sample Video.tsx).

settle(END);
export const Explainer: React.FC = () => <Timeline end={END} />;
