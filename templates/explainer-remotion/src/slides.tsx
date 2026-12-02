// Slides to video without a hand-written scene list. `vv.py slides <deck.html> --code <this folder>` captures every slide
// state into public/slides/ and writes src/states.json (slide, step, cue word, image). addSlides() adds one full-frame
// scene per state, cued on its data-cue word (or the slide's first spoken word), in deck order. The timing and layout
// checks in timeline.tsx still run; a cue that isn't spoken stops the build with "cue not found".
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { FPS } from "./ui";
import { add, at, start } from "./timeline";
import STATES from "./states.json";

export type State = { slide: number; step: number; layout?: string; cue: string; notes: string; img: string };
const firstWord = (s: string) => (s.match(/[A-Za-z0-9']+/) || [""])[0];

// Photo slides get a slow push-in (4% over 8 s) so a held photo isn't a frozen frame; `since` carries the push
// across the slide's build steps (each step is its own scene) so it doesn't jump back.
export const SlideImg: React.FC<{ img: string; push?: boolean; since?: number }> = ({ img, push = false, since = 0 }) => {
  const t = since + useCurrentFrame() / FPS;
  const k = push ? interpolate(t, [0, 8], [1, 1.04], { extrapolateRight: "clamp" }) : 1;
  return (
    <AbsoluteFill style={{ background: "black", overflow: "hidden" }}>
      <Img src={staticFile(`slides/${img}`)} style={{ width: "100%", height: "100%", transform: `scale(${k})`, transformOrigin: "60% 50%" }} />
    </AbsoluteFill>
  );
};

// from/to: 1-based slide numbers to include (e.g. skip a title slide that an opening clip replaces).
export const addSlides = (opts: { from?: number; to?: number } = {}) => {
  const states = (STATES as State[]).filter((s) => s.slide >= (opts.from ?? 1) && s.slide <= (opts.to ?? 1e9));
  const notesOf = new Map(states.filter((s) => s.step === 0).map((s) => [s.slide, s.notes]));
  const slideStart = new Map<number, number>();
  for (const s of states) {
    const cue = s.cue || firstWord(notesOf.get(s.slide) || "");
    const t = s.step === 0 ? start(cue) : Math.max(0, at(cue) - 0.1);
    if (s.step === 0) slideStart.set(s.slide, t);
    add(t, <SlideImg img={s.img} push={s.layout === "photo"} since={t - (slideStart.get(s.slide) ?? t)} />, { step: s.step > 0, slide: true });
  }
};
