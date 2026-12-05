// A small "where we are" strip at the top left of every scene: the chapters as dots on a line, the current one lit, the
// ones done in the cool color, the rest dim. It complements a big returning map (Roadmap, a diagram) shown between
// chapters; the strip keeps the place visible while a chapter runs.
// Off until Video.tsx calls chapter(); hidden on scenes added with { opening: true } or { map: true } (scenes that show
// the place themselves: the big map, Tracker, an end card).
//   chapter("Voice", start("next"));   // in narration order, at the scene where the chapter begins
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { FPS, ICE, MONO, MUTE, WARM } from "./ui";

const CHAPTERS: { name: string; t: number }[] = [];
export const chapter = (name: string, t: number) => { CHAPTERS.push({ name, t }); return t; };
export const progressOn = () => CHAPTERS.length > 1;
export const chapterList = () => CHAPTERS;   // settle() logs them for `vv.py chapters --code`
export const PROGRESS_BAND = 104;   // px from the top of the 1080 frame kept clear of scene text when the strip shows

export const Progress: React.FC<{ hidden: boolean }> = ({ hidden }) => {
  const f = useCurrentFrame() / FPS;
  if (hidden || !progressOn()) return null;
  let cur = -1;
  CHAPTERS.forEach((c, i) => { if (f >= c.t) cur = i; });
  if (cur < 0) return null;
  const o = interpolate(f, [CHAPTERS[0].t, CHAPTERS[0].t + 0.4], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity: o }}>
      {/* inside the graphics-safe area (EBU R 95: 5% of each edge) */}
      <div data-progress style={{ position: "absolute", top: 54, left: 96, display: "flex", alignItems: "center", gap: 14, fontFamily: MONO, fontSize: CHAPTERS.length > 6 ? 23 : CHAPTERS.length > 4 ? 28 : 34, letterSpacing: "0.06em", textTransform: "uppercase", whiteSpace: "nowrap" }}>
        {CHAPTERS.map((c, i) => {
          const col = i === cur ? WARM : i < cur ? ICE : MUTE;
          return (
            <React.Fragment key={c.name}>
              {i > 0 && <div style={{ width: CHAPTERS.length > 6 ? 22 : 34, height: 3, background: i <= cur ? ICE : MUTE, opacity: 0.6 }} />}
              <div style={{ width: 18, height: 18, borderRadius: 9, background: i <= cur ? col : "transparent", boxShadow: `0 0 0 3px ${col}` }} />
              <div style={{ color: col, fontWeight: i === cur ? 700 : 400 }}>{c.name}</div>
            </React.Fragment>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
