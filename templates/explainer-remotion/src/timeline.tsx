// Word-cued timeline with automatic timing fixes, crossfades, a timing report and a layout check.
// Video.tsx calls at()/start() for cue times (in the order the words are spoken), add() for each scene,
// then settle(END) once. settle() lets the picture trail the voice when a build would flash, and prints
// a report: `npx remotion compositions src/index.ts --log=verbose | grep TIMING`.
// Layout check: once per scene, when all its builds are on screen, every piece of text is measured; text that spills
// out of its box or off the frame is logged as LAYOUT. Render with --log=verbose and grep LAYOUT (0 lines to go on).
import React, { useLayoutEffect, useRef } from "react";
import { AbsoluteFill, Audio, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from "remotion";
import { FPS, SceneStart } from "./ui";
import { CAPTION_BAND, CAPTIONS_ON, Captions } from "./captions";
import { PROGRESS_BAND, Progress, chapterList, progressOn } from "./progress";
import WORDS from "./words.json";
import CAPTIONS from "./captions.json";

export const MIN_HOLD = 1.5;   // every build stays on screen at least this long before the cut
export const MIN_SCENE = 2.0;  // no scene is shorter than this
export const MIN_STEP = 1.2;   // a build step on a picture already on screen (add(t, el, { step: true })) stays at least this long
export const MAX_LAG = 1.5;    // the picture may trail the voice by up to this much to honour the two above
export const XFADE = 0.3;      // crossfade between scenes (seconds)

const W = WORDS as [number, string][];
const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9]+/g, "");
let cursor = 0;
const cues: number[] = [];

// Time of the next occurrence of a word or phrase, searching forward from the last match.
// Cues must be called in the order the words are spoken. Every cue counts as a build for the timing check.
export const at = (phrase: string): number => {
  const parts = phrase.split(" ").map(norm);
  for (let i = cursor; i < W.length; i++) {
    if (parts.every((p, k) => W[i + k] && norm(W[i + k][1]).startsWith(p))) {
      cursor = i + 1;
      cues.push(W[i][0]);
      return W[i][0];
    }
  }
  throw new Error(`cue not found after word ${cursor}: "${phrase}"`);
};
export const start = (phrase: string) => Math.max(0, at(phrase) - 0.12);   // a scene starts just before its first word
// Register a build time that isn't a word cue (e.g. t + 0.3), so the timing check sees it.
export const cue = (t: number) => (cues.push(t), t);

type Kind = { step?: boolean; slide?: boolean; opening?: boolean; map?: boolean };   // map: shows the place itself (no progress strip)
type Scene = [number, React.ReactNode, boolean?, Kind?];   // start, element, is a build step, kind
const scenes: Scene[] = [];
export const add = (t: number, el: React.ReactNode, opts: Kind = {}) => { scenes.push([t, el, !!opts.step, opts]); };

const CHECK = new Map<number, number>();   // frame -> scene start, one per scene, when all its builds are on screen
const fmt = (t: number) => `${Math.floor(t / 60)}:${(t % 60).toFixed(1).padStart(4, "0")}`;

// Hold each scene until its last build has been on screen MIN_HOLD (and the scene is at least MIN_SCENE long),
// by starting the next scene up to MAX_LAG late. Whatever can't be fixed that way is printed as a PROBLEM.
export const settle = (end: number) => {
  scenes.sort((x, y) => x[0] - y[0]);
  const asCalled = scenes.map((s) => s[0]);   // scene starts before any are held, to find each chapter's first scene
  const held: string[] = [];
  const problems: string[] = [];
  for (let i = 0; i < scenes.length; i++) {
    const a = scenes[i][0];
    let b = i + 1 < scenes.length ? scenes[i + 1][0] : end;
    const last = Math.max(a, ...cues.filter((c) => c >= a && c < b));
    // A build step needs MIN_STEP before the next step, but MIN_HOLD before the cut to a new picture.
    const nextIsStep = i + 1 < scenes.length && !!scenes[i + 1][2];
    const need = scenes[i][2] ? a + (nextIsStep ? MIN_STEP : MIN_HOLD) : Math.max(last + MIN_HOLD, a + MIN_SCENE);
    if (b < need && i + 1 < scenes.length) {
      // The scene after next may be pushed too (by up to MAX_LAG), so the next scene still lasts MIN_SCENE.
      const nextLen = scenes[i + 1][2] ? MIN_STEP : MIN_SCENE;
      const limit = i + 2 < scenes.length ? scenes[i + 2][0] + MAX_LAG - nextLen : end - nextLen;
      const nb = Math.min(need, b + MAX_LAG, limit);
      if (nb > b) {
        held.push(`${fmt(b)}: next scene waits ${(nb - b).toFixed(1)} s so the build at ${fmt(last)} holds`);
        // The voice has started the next scene's line while the old picture is still up: with drawn captions, its first
        // words appear over the wrong picture (the next scene's key word flashes on the end of the previous screen).
        // Move the build earlier instead of holding.
        (CAPTIONS as { start: number; text: string }[]).filter((c) => c.start >= b - 0.15 && c.start < nb - 0.1).forEach((c) =>
          problems.push(`${fmt(c.start)}: caption "${c.text.slice(0, 40)}" starts on the previous picture, because the cut waits ${(nb - b).toFixed(1)} s for the build at ${fmt(last)}. Cue that build earlier.`));
        scenes[i + 1][0] = nb;
        b = nb;
        if (i + 2 < scenes.length && scenes[i + 2][0] < nb + nextLen) {
          held.push(`${fmt(scenes[i + 2][0])}: the scene after waits ${(nb + nextLen - scenes[i + 2][0]).toFixed(1)} s to keep the next one ${nextLen} s long`);
          scenes[i + 2][0] = nb + nextLen;
        }
      }
    }
    CHECK.set(Math.round(Math.min(b - 0.1, Math.max(a + 0.7, last + 0.7)) * FPS), a);
    if (b < need - 0.05) problems.push(`${fmt(a)}: ${scenes[i][2] ? "build step" : "scene"} lasts ${(b - a).toFixed(1)} s, last build at ${fmt(last)} holds ${(b - last).toFixed(1)} s (need ${MIN_HOLD} s). Move the build earlier, merge the scene, or reword.`);
  }
  // A video made from slides opens on a short real-looking clip or photo under the first sentence, not on a slide
  // (opening on a slide reads as a recorded deck). Opening scene: add(0, <Opening …/>, { opening: true }).
  if (scenes.length && scenes[0][3]?.slide)
    problems.push("0:00: the video starts on a slide. Open on a short clip or photo under the first sentence (screens.tsx Opening; SLIDES-AND-VIDEO step 8), then addSlides({ from: 2 }).");
  // The progress strip comes and goes if a scene with speech hides it (it showed on
  // some parts and not others). { map: true } is for cards with no voice (opening, part and end
  // cards); a diagram or picture under the narration keeps the strip.
  if (progressOn()) scenes.forEach((sc, i) => {
    const a = sc[0], b = i + 1 < scenes.length ? scenes[i + 1][0] : end;
    if (sc[3]?.map && W.some(([t]) => t >= a + 0.2 && t < b - 0.2))
      problems.push(`${fmt(a)}: the progress strip is hidden on a scene with narration ({ map: true }). Keep map only for the cards; drop it here.`);
  });
  console.log(`TIMING ${scenes.length} scenes, ${held.length} held automatically, ${problems.length} problem(s)`);
  held.forEach((h) => console.log(`TIMING held    ${h}`));
  problems.forEach((p) => console.log(`TIMING PROBLEM ${p}`));
  console.log(`TIMING layout check frames: ${[...CHECK.keys()].join(",")}`);
  // One line per chapter for `vv.py chapters --code`: where its voice starts and where its first scene starts after
  // holds (a held scene can start up to MAX_LAG after the voice). The clip starts at the earlier of the two.
  chapterList().forEach((c) => {
    const i = asCalled.findIndex((t) => t >= c.t - 0.05);
    const scene = i >= 0 ? scenes[i][0] : c.t;
    console.log(`TIMING chapter ${c.t.toFixed(2)} ${scene.toFixed(2)} ${c.name}`);
  });
};

// Logs text that spills out of its bordered box (card, chip, box) or off the video frame.
const LayoutProbe: React.FC<{ at: number | undefined; children: React.ReactNode }> = ({ at: sceneT, children }) => {
  const ref = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    if (sceneT === undefined || !ref.current) return;
    const handle = delayRender("layout check");
    const root = ref.current;
    // wait for pictures to decode too: the picture-size check needs their own pixel sizes
    const imgs = Array.from(root.querySelectorAll("img"));
    setTimeout(() => { Promise.all(imgs.map((im) => im.decode().catch(() => undefined))).then(() => { measure(root, sceneT); continueRender(handle); }); }, 50);
  });
  return <AbsoluteFill ref={ref}>{children}</AbsoluteFill>;
};
let PROGRESS_SHOWN = false;   // whether the scene being measured shows the progress strip
const measure = (root: HTMLElement, sceneT: number) => {
    const fr = root.getBoundingClientRect();   // the video frame, in page pixels
    // Pictures shown bigger than their own pixels look blurry or grainy (a settings screenshot shown at
    // 2.2x looked blurry). Blurred backdrops are skipped. A file that was enlarged before it went in can't be seen here.
    root.querySelectorAll<HTMLImageElement>("img").forEach((img) => {
      if (!img.naturalWidth || /\.svg($|\?)/i.test(img.src) || getComputedStyle(img).filter.includes("blur")) return;   // SVGs scale cleanly
      const r = img.getBoundingClientRect(), px = fr.width / 1920;
      const k = Math.max(r.width / px / img.naturalWidth, r.height / px / img.naturalHeight);
      if (k > 1.4) console.log(`LAYOUT ${fmt(sceneT)} picture ${decodeURIComponent(img.src.split("/").pop() || "")} is shown at ${k.toFixed(1)}x its own pixels, so it looks blurry (keep it under 1.4x: a wider view, a bigger original, or redraw it at 2-3x)`);
    });
    // A screenshot's edges fade over 28 px where the view cuts through it, so whatever sits there fades too (text
    // and highlights crowded the edges). Highlights stand in for the content that matters.
    root.querySelectorAll<HTMLElement>("[data-cut]").forEach((win) => {
      const w = win.getBoundingClientRect(), px = fr.width / 1920, cut = win.dataset.cut || "", m = 40;
      win.querySelectorAll<SVGRectElement>("rect[data-mark]").forEach((rc) => {
        const r = rc.getBoundingClientRect();
        const near = [cut.includes("l") && r.left - w.left < m * px ? "left" : "", cut.includes("r") && w.right - r.right < m * px ? "right" : "",
          cut.includes("t") && r.top - w.top < m * px ? "top" : "", cut.includes("b") && w.bottom - r.bottom < m * px ? "bottom" : ""].filter(Boolean);
        if (near.length) console.log(`LAYOUT ${fmt(sceneT)} a highlight on a screenshot sits within ${m} px of the view's faded ${near.join(" and ")} edge (widen that view so the content has room)`);
      });
    });
    root.querySelectorAll<HTMLElement>("*").forEach((el) => {
      const text = Array.from(el.childNodes).filter((n) => n.nodeType === 3 && n.textContent!.trim()).map((n) => n.textContent!.trim()).join(" ");
      if (!text) return;
      const r = el.getBoundingClientRect();
      // inside a camera window (diagram.tsx Camera): text outside the window is clipped off screen, not misplaced
      const camWin = el.closest("[data-camera]");
      if (camWin) { const c = camWin.getBoundingClientRect(); if (r.left < c.left - 1 || r.right > c.right + 1 || r.top < c.top - 1 || r.bottom > c.bottom + 1) return; }
      const say = (what: string) => console.log(`LAYOUT ${fmt(sceneT)} "${text.slice(0, 50)}" ${what}`);
      if (text.includes(";")) say("uses a semicolon (reads as AI-written; rephrase without it)");
      if (r.left < fr.left - 1 || r.top < fr.top - 1 || r.right > fr.right + 1 || r.bottom > fr.bottom + 1) say("runs off the frame");
      if (CAPTIONS_ON && !el.closest("[data-caption]") && r.bottom > fr.bottom - CAPTION_BAND * (fr.height / 1080)) say("sits where the drawn captions go (keep the bottom band clear)");
      if (PROGRESS_SHOWN && !el.closest("[data-progress]") && r.top < fr.top + PROGRESS_BAND * (fr.height / 1080)) say("sits where the progress strip goes (keep the top band clear, or add the scene with { map: true })");
      if (parseFloat(getComputedStyle(el).borderTopWidth) > 0 && (el.scrollHeight > el.clientHeight + 2 || el.scrollWidth > el.clientWidth + 2)) say("overflows its own box");
      // one-line text (white-space: nowrap) wider than the element that holds it: the element's own rectangle stays inside
      // its card, so the checks below miss it, but the words run past the card's edge (and can run under an arrow).
      else if (getComputedStyle(el).whiteSpace === "nowrap" && el.scrollWidth > el.clientWidth + 2) {
        // only when the words pass the edge of the card around them (running into the card's padding is fine)
        let box: HTMLElement | null = el.parentElement;
        while (box && !(parseFloat(getComputedStyle(box).borderTopWidth) > 0)) box = box.parentElement;
        const scale = el.clientWidth ? r.width / el.clientWidth : 1;
        const right = r.left + el.scrollWidth * scale;
        const edge = box ? box.getBoundingClientRect().right - parseFloat(getComputedStyle(box).borderRightWidth) * scale : fr.right;
        if (right > edge + 1) say("is wider than its box (the words run past its edge)");
      }
      for (let p = el.parentElement, k = 0; p && k < 8; p = p.parentElement, k++) {
        if (parseFloat(getComputedStyle(p).borderTopWidth) > 0) {
          const q = p.getBoundingClientRect();
          if (r.bottom > q.bottom + 1 || r.right > q.right + 1 || r.left < q.left - 1 || r.top < q.top - 1) say("spills out of its box");
          break;
        }
      }
    });
    // Boxes that overlap each other (absolutely placed cards in a diagram): neither the text nor its own box shows it.
    const boxes = Array.from(root.querySelectorAll<HTMLElement>("*")).filter((el) => parseFloat(getComputedStyle(el).borderTopWidth) > 0 && getComputedStyle(el).opacity !== "0");
    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
      const A = boxes[i], B = boxes[j];
      if (A.contains(B) || B.contains(A)) continue;
      const a = A.getBoundingClientRect(), b = B.getBoundingClientRect();
      const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left), oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (ox > 4 && oy > 4) console.log(`LAYOUT ${fmt(sceneT)} box "${(A.textContent || "").trim().slice(0, 30)}" overlaps box "${(B.textContent || "").trim().slice(0, 30)}"`);
    }
};

const FadeIn: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ opacity: interpolate(f, [0, XFADE * FPS], [0, 1], { extrapolateRight: "clamp" }) }}>{children}</AbsoluteFill>;
};

// The video: each scene runs XFADE past the next one's start, and the next one fades in over it.
// voice: the narration file in public/ (default voice.wav); null renders without sound (the sample, before you voice it).
export const Timeline: React.FC<{ end: number; voice?: string | null }> = ({ end, voice = "voice.wav" }) => {
  const frame = useCurrentFrame();
  const f = frame / FPS;
  const checkAt = CHECK.get(frame);
  // the scene on screen now (the later one during a crossfade): no progress strip on openings and scenes that show the place
  let now = -1;
  scenes.forEach(([a], i) => { if (f >= a) now = i; });
  const kind = now >= 0 ? scenes[now][3] : undefined;
  const hideProgress = !progressOn() || now < 0 || !!kind?.opening || !!kind?.map;
  PROGRESS_SHOWN = !hideProgress;
  return (
    <AbsoluteFill style={{ background: "black" }}>
      {scenes.map(([a, el], i) => {
        const b = i + 1 < scenes.length ? scenes[i + 1][0] + XFADE : end;
        const from = Math.round(a * FPS);
        return (
          <Sequence key={i} from={from} durationInFrames={Math.max(1, Math.round(b * FPS) - from)}>
            <SceneStart.Provider value={a}><LayoutProbe at={checkAt === a ? a : undefined}>{i === 0 ? el : <FadeIn>{el}</FadeIn>}</LayoutProbe></SceneStart.Provider>
          </Sequence>
        );
      })}
      {voice && <Audio src={staticFile(voice)} />}
      <Progress hidden={hideProgress} />
      {CAPTIONS_ON && <Captions />}
      <AbsoluteFill style={{ background: "black", opacity: interpolate(f, [end - 1, end], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }} />
    </AbsoluteFill>
  );
};
