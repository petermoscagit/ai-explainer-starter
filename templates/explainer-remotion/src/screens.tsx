// Scenes for product videos built from screen recordings, demo clips and screenshots, plus the opening and the end card.
// Cue times (t) are narration seconds from words.json. Screenshots go in public/img, clips in public/clips.
import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Appear, BG, Chip, DIM, DISPLAY, FONT, FPS, GREEN, ICE, LINE, MONO, MUTE, PANEL, SLIDE_BG, TEXT, WARM, useIn, useSince } from "./ui";
import { BRAND } from "./brand";
import { CAPTIONS_ON } from "./captions";

// Demo footage or a screen recording, full frame, with an optional chip.
export const Footage: React.FC<{ src: string; from?: number; rate?: number; chip?: string; chipT?: number }> = ({ src, from = 0, rate = 1, chip, chipT = 0 }) => (
  <AbsoluteFill style={{ background: BG, fontFamily: FONT }}>
    <OffthreadVideo src={staticFile(`clips/${src}.mp4`)} startFrom={Math.round(from * FPS)} playbackRate={rate} muted
      style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    {chip && <AbsoluteFill style={{ justifyContent: "flex-end", padding: 70 }}><Appear t={chipT}><Chip color={ICE}>{chip}</Chip></Appear></AbsoluteFill>}
  </AbsoluteFill>
);

// A screenshot, fitted in the frame over its own blurred copy, with a slow push-in.
// Marks are dashed boxes in the source image's pixels.
type Mark = { x: number; y: number; w: number; h: number; t: number };
export const Shot: React.FC<{ img: string; iw: number; ih: number; dur: number; chip?: string; chipT?: number; chipColor?: string; chip2?: string; chip2T?: number; marks?: Mark[]; boxH?: number }> =
  ({ img, iw, ih, dur, chip, chipT = 0, chipColor = ICE, chip2, chip2T = 0, marks = [], boxH = 860 }) => {
  const s = 1;   // no push-in: a moving screenshot shimmers. For zooms and highlights use capture.tsx
  void dur;
  const k = Math.min(1760 / iw, boxH / ih);
  const w = iw * k, h = ih * k;
  return (
    <AbsoluteFill style={{ background: BG, fontFamily: FONT, color: TEXT }}>
      <Img src={staticFile(`img/${img}`)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", filter: "blur(22px) brightness(.28)", transform: "scale(1.1)" }} />
      <AbsoluteFill style={{ alignItems: "center", paddingTop: 40 + (boxH - h) / 2 }}>
        <div style={{ position: "relative", width: w, height: h, transform: `scale(${s})` }}>
          <Img src={staticFile(`img/${img}`)} style={{ width: w, height: h, borderRadius: 14, boxShadow: "0 20px 60px rgba(0,0,0,.5)" }} />
          <svg width={w} height={h} style={{ position: "absolute", left: 0, top: 0 }}>
            {marks.map((m, i) => <DashBox key={i} m={m} k={k} />)}
          </svg>
        </div>
      </AbsoluteFill>
      {chip && <AbsoluteFill style={{ justifyContent: "flex-end", padding: "0 70px 50px" }}>
        <div style={{ display: "flex", gap: 24 }}><Appear t={chipT}><Chip color={chipColor}>{chip}</Chip></Appear>{chip2 && <Appear t={chip2T}><Chip color={ICE}>{chip2}</Chip></Appear>}</div>
      </AbsoluteFill>}
    </AbsoluteFill>
  );
};
const DashBox: React.FC<{ m: Mark; k: number }> = ({ m, k }) => (
  <rect x={m.x * k} y={m.y * k} width={m.w * k} height={m.h * k} rx={14} fill="none" stroke={WARM} strokeWidth={7} strokeDasharray="20 14" opacity={useIn(m.t, 0.4)} />
);

// Two screenshots side by side, each appearing when it's named.
export const Pair: React.FC<{ a: { img: string; iw: number; ih: number; t: number }; b: { img: string; iw: number; ih: number; t: number }; chip: string; chipT: number }> = ({ a, b, chip, chipT }) => {
  const one = (p: { img: string; iw: number; ih: number; t: number }) => {
    const k = Math.min(840 / p.iw, 760 / p.ih);
    return <Appear t={p.t}><Img src={staticFile(`img/${p.img}`)} style={{ width: p.iw * k, height: p.ih * k, borderRadius: 14, boxShadow: "0 20px 60px rgba(0,0,0,.5)" }} /></Appear>;
  };
  return (
    <AbsoluteFill style={{ background: BG, fontFamily: FONT, color: TEXT }}>
      <Img src={staticFile(`img/${a.img}`)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", filter: "blur(22px) brightness(.28)", transform: "scale(1.1)" }} />
      <AbsoluteFill style={{ flexDirection: "row", alignItems: "center", justifyContent: "center", gap: 50, paddingBottom: 80 }}>{one(a)}{one(b)}</AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "flex-end", padding: "0 70px 50px" }}><Appear t={chipT}><Chip color={ICE}>{chip}</Chip></Appear></AbsoluteFill>
    </AbsoluteFill>
  );
};

// A process strip across the top of a scene: the step being taught is lit warm, steps already taught stay ice.
// steps: the step names; cues: (step index, time) in narration order. Put it inside a Screen scene.
export const Tracker: React.FC<{ steps: string[]; cues: { i: number; t: number }[] }> = ({ steps, cues }) => {
  const since = cues.map((c) => useSince(c.t));
  const done = new Set<number>();
  let cur = -1;
  cues.forEach((c, k) => { if (since[k] >= 0) { done.add(c.i); cur = c.i; } });
  return (
    <div style={{ position: "absolute", top: 46, left: 150, right: 150, display: "flex", gap: 14, fontFamily: FONT }}>
      {steps.map((st, i) => {
        const c = i === cur ? WARM : done.has(i) ? ICE : LINE;
        return <div key={st} style={{ flex: 1, textAlign: "center", fontSize: 32, fontWeight: 700, padding: "12px 0", borderRadius: 14, border: `3px solid ${c}`, color: i === cur ? WARM : done.has(i) ? TEXT : MUTE, background: PANEL }}>{st}</div>;
      })}
    </div>
  );
};

// End card: your logo (BRAND.logo in brand.ts; none by default) on the backdrop, an optional line, and optionally the
// month and year (for a video whose facts go stale) and a byline. Add it 1.5 s after the last word and hold about 3 s:
// see the sample Video.tsx.
//   add(CARD, <EndCard t={cue(CARD + 0.1)} line="…" date="December 2026" byline="Video by …" />, { map: true });
export const EndCard: React.FC<{ t: number; line?: string; date?: string; byline?: string }> = ({ t, line, date, byline }) => (
  <AbsoluteFill style={{ background: BG, alignItems: "center", justifyContent: "center", fontFamily: DISPLAY, color: TEXT }}>
    {SLIDE_BG && <Img src={staticFile(SLIDE_BG)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover" }} />}
    {BRAND.logo && <Appear t={t}><Img src={staticFile(BRAND.logo)} style={{ width: 560 }} /></Appear>}
    {line && <Appear t={t + 0.6}><div style={{ marginTop: 50, fontSize: 56, fontWeight: 700 }}>{line}</div></Appear>}
    {(byline || date) && <Appear t={t + 0.5}><div style={{ marginTop: 60, fontFamily: FONT, fontSize: 25, lineHeight: 1.5, color: DIM, textAlign: "center", whiteSpace: "nowrap" }}>
      {byline}{byline && date ? <br /> : null}{date}</div></Appear>}
  </AbsoluteFill>
);

// Two-tone headline: the first line in the accent color, the rest in the text color (break at a natural pause;
// whole lines only).
export const TwoTone: React.FC<{ lead: string; rest: string; size?: number }> = ({ lead, rest, size = 100 }) => (
  <div style={{ fontFamily: DISPLAY, fontWeight: 700, fontSize: size, lineHeight: 1.05, letterSpacing: "-0.01em" }}>
    <div style={{ color: WARM }}>{lead}</div><div style={{ color: TEXT }}>{rest}</div>
  </div>
);

// Opening: a short real-looking clip (or a still with a slow push-in) under the first sentence, with the title set in
// code so the words are exact. Clip from `vv.py still` then `vv.py clip` (EXPLAINER-PLAYBOOK, "Slides to video");
// "no text, no logos, no added people". It holds on its last frame (<name>-end.jpg) if the
// sentence runs longer than the clip. Use: add(0, <Opening clip="clips/opening.mp4" kicker="…" title="…" />, { opening: true }).
export const Opening: React.FC<{ clip?: string; still?: string; kicker?: string; title: string; titleAt?: number; rate?: number }> =
  ({ clip, still, kicker, title, titleAt = 0.8, rate = 1 }) => {
  const f = useCurrentFrame() / FPS;
  const o = interpolate(f, [titleAt, titleAt + 0.8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const push = interpolate(f, [0, 8], [1, 1.05], { extrapolateRight: "clamp" });
  const fill: React.CSSProperties = { position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" };
  return (
    <AbsoluteFill style={{ background: "black" }}>
      {clip ? (
        <>
          <Img src={staticFile(clip.replace(/\.mp4$/, "-end.jpg"))} style={fill} />
          <Sequence durationInFrames={Math.round((5.9 / rate) * FPS)} layout="none"><OffthreadVideo src={staticFile(clip)} muted playbackRate={rate} style={fill} /></Sequence>
        </>
      ) : still ? <Img src={staticFile(still)} style={{ ...fill, transform: `scale(${push})` }} /> : null}
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(8,12,16,.8) 0%, rgba(8,12,16,.45) 40%, rgba(8,12,16,0) 65%)" }} />
      <div style={{ position: "absolute", left: 120, bottom: CAPTIONS_ON ? 250 : 150, opacity: o, color: TEXT, maxWidth: 1000 }}>
        {kicker && <div style={{ fontFamily: MONO, fontSize: 32, letterSpacing: "0.1em", textTransform: "uppercase", color: DIM }}>{kicker}</div>}
        <div style={{ fontFamily: DISPLAY, fontSize: 88, fontWeight: 700, lineHeight: 1.04, marginTop: 14 }}>{title}</div>
      </div>
    </AbsoluteFill>
  );
};

// A feature screen in one fixed layout, so a run of features reads as one series: on the left a kicker, a short headline, up to three short points (a few words each, each on its
// spoken word), an optional tag, and a "why this matters to you" line with an accent bar; on the right the picture, large.
// A common mistake is a screenshot that fills a quarter of the frame, where nobody can read it. Here the picture gets the right 55% of the frame, a screenshot shows only `crop` (its own pixels), and a crop shrunk below
// 80% of real size prints a LAYOUT line. One solid highlight with a spotlight, on its word (EXPLAINER-VISUALS.md).
// Pass `visual` instead of `img` for a diagram or chart. Keep the left text short: the voice carries the detail.
type FPoint = { text: string; t: number };
type FRect = { x: number; y: number; w: number; h: number };
const warned = new Set<string>();
export const Feature: React.FC<{ kicker?: string; title: string; titleT?: number; points?: FPoint[]; tag?: string; tagT?: number;
  why?: string; whyT?: number; whyLabel?: string; img?: string; iw?: number; ih?: number; crop?: FRect; hi?: FRect & { t: number };
  visual?: React.ReactNode }> =
  ({ kicker, title, titleT = 0, points = [], tag, tagT = 0, why, whyT = 0, whyLabel = "Why it matters", img, iw = 0, ih = 0, crop, hi, visual }) => {
  const BOX_W = 980, BOX_H = 740;   // the picture's area: right side, inside the safe area and above the caption band
  const c = crop ?? { x: 0, y: 0, w: iw, h: ih };
  const k = img ? Math.min(BOX_W / c.w, BOX_H / c.h) : 1;
  if (img && k < 0.8 && !warned.has(img)) {
    warned.add(img);
    console.log(`LAYOUT screenshot ${img} shown at ${Math.round(k * 100)}% of its real size; app text will be hard to read. Crop tighter (crop) or use Capture.`);
  }
  const hiOn = useIn(hi ? hi.t : 1e9, 0.4);
  return (
    <AbsoluteFill style={{ background: BG, fontFamily: FONT, color: TEXT }}>
      {SLIDE_BG && <Img src={staticFile(SLIDE_BG)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover" }} />}
      <div style={{ position: "absolute", left: 96, top: 150, width: 700 }}>
        {kicker && <div style={{ fontFamily: MONO, fontSize: 28, letterSpacing: "0.08em", textTransform: "uppercase", color: DIM }}>{kicker}</div>}
        <Appear t={titleT}><div style={{ fontFamily: DISPLAY, fontSize: 78, fontWeight: 700, lineHeight: 1.04, marginTop: 14 }}>{title}</div></Appear>
        <div style={{ marginTop: 34 }}>
          {points.slice(0, 3).map((p) => (
            <Appear key={p.text} t={p.t}><div style={{ fontSize: 44, fontWeight: 600, lineHeight: 1.25, marginTop: 10, color: TEXT }}><span style={{ color: ICE }}>– </span>{p.text}</div></Appear>
          ))}
        </div>
        {tag && <Appear t={tagT} style={{ marginTop: 30 }}><div style={{ display: "inline-block", fontFamily: MONO, fontSize: 24, letterSpacing: "0.06em", textTransform: "uppercase", color: GREEN, border: `2px solid ${GREEN}`, borderRadius: 30, padding: "8px 20px" }}>{tag}</div></Appear>}
        {why && <Appear t={whyT} style={{ marginTop: 36 }}>
          <div style={{ borderLeft: `6px solid ${WARM}`, paddingLeft: 24 }}>
            <div style={{ fontFamily: MONO, fontSize: 24, letterSpacing: "0.08em", textTransform: "uppercase", color: WARM }}>{whyLabel}</div>
            <div style={{ fontSize: 38, lineHeight: 1.3, marginTop: 6, color: TEXT }}>{why}</div>
          </div>
        </Appear>}
      </div>
      <div style={{ position: "absolute", right: 96, top: 150, width: BOX_W, height: BOX_H, display: "flex", alignItems: "center", justifyContent: "center" }}>
        {img ? (
          <div style={{ position: "relative", width: c.w * k, height: c.h * k, overflow: "hidden", borderRadius: 16, boxShadow: "0 20px 60px rgba(0,0,0,.5)" }}>
            <Img src={staticFile(`img/${img}`)} style={{ position: "absolute", left: -c.x * k, top: -c.y * k, width: iw * k, height: ih * k, maxWidth: "none" }} />
            {hi && <svg width={c.w * k} height={c.h * k} style={{ position: "absolute", left: 0, top: 0 }}>
              <defs><mask id="spot"><rect width="100%" height="100%" fill="white" /><rect x={(hi.x - c.x) * k} y={(hi.y - c.y) * k} width={hi.w * k} height={hi.h * k} rx={10} fill="black" /></mask></defs>
              <rect width="100%" height="100%" fill="black" opacity={0.45 * hiOn} mask="url(#spot)" />
              <rect x={(hi.x - c.x) * k} y={(hi.y - c.y) * k} width={hi.w * k} height={hi.h * k} rx={10} fill="none" stroke={WARM} strokeWidth={6} opacity={hiOn} />
            </svg>}
          </div>
        ) : visual}
      </div>
    </AbsoluteFill>
  );
};
