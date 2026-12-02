// Scene types. Cue times (t) are narration seconds, read from words.json (use at("phrase") in Video.tsx).
// Clips go in public/clips/, stills in public/img/. Change the wording through props; keep the mechanics.
import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Appear, Arrow, BG, Box, Chip, DIM, FONT, FPS, GREEN, ICE, Kicker, LINE, MUTE, PANEL, RED, Screen, TEXT, WARM, useGrow, useIn, useSince } from "./ui";

// Real footage (public/clips/<src>.mp4, 16:9), with an optional lower-third chip.
export const Clip: React.FC<{ src: string; from?: number; rate?: number; label?: string; labelT?: number; labelColor?: string }> = ({ src, from = 0, rate = 1, label, labelT = 0, labelColor }) => (
  <AbsoluteFill style={{ background: BG, fontFamily: FONT }}>
    <OffthreadVideo src={staticFile(`clips/${src}.mp4`)} startFrom={Math.round(from * FPS)} playbackRate={rate} muted
      style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    {label && (
      <AbsoluteFill style={{ justifyContent: "flex-end", padding: 90 }}>
        <Appear t={labelT}><Chip color={labelColor}>{label}</Chip></Appear>
      </AbsoluteFill>
    )}
  </AbsoluteFill>
);

// A picture: a still image, or an AI clip (.mp4) that plays once and then holds on its last frame (<name>-end.jpg).
const AI_CLIP_SECONDS = 5.9;
// rate below 1 stretches a clip over a longer scene (keep it at 0.8 or above, or the motion looks slow).
const Pic: React.FC<{ src: string; style: React.CSSProperties; rate?: number }> = ({ src, style, rate = 1 }) => {
  if (!src.endsWith(".mp4")) return <Img src={staticFile(src)} style={style} />;
  const s = { ...style, position: "absolute" as const, inset: 0 };
  return (
    <>
      <Img src={staticFile(src.replace(/\.mp4$/, "-end.jpg"))} style={s} />
      <Sequence durationInFrames={Math.round((AI_CLIP_SECONDS / rate) * FPS)} layout="none">
        <OffthreadVideo src={staticFile(src)} muted playbackRate={rate} style={s} />
      </Sequence>
    </>
  );
};

// A photo with a slow push-in (pans belong on photos, not on words). AI clips move on their own, so no push-in.
export const Photo: React.FC<{ src: string; dur: number; children?: React.ReactNode; dim?: number; rate?: number }> = ({ src, dur, children, dim = 0.75, rate }) => {
  const f = useCurrentFrame();
  const s = src.endsWith(".mp4") ? 1 : interpolate(f, [0, dur * FPS], [1, 1.07]);
  return (
    <AbsoluteFill style={{ background: BG, fontFamily: FONT, color: TEXT }}>
      <Pic src={src} rate={rate} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${s})`, filter: `brightness(${dim})` }} />
      <AbsoluteFill>{children}</AbsoluteFill>
    </AbsoluteFill>
  );
};

// Title card: a kicker, the title, and an optional line under it.
export const Title: React.FC<{ kicker?: string; title: string; sub?: string; t: number; subT?: number }> = ({ kicker, title, sub, t, subT }) => (
  <Screen>
    <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", height: "100%", gap: 36 }}>
      {kicker && <Appear t={t}><Kicker>{kicker}</Kicker></Appear>}
      <Appear t={t}><div style={{ fontSize: 120, fontWeight: 700, lineHeight: 1.05, maxWidth: 1500 }}>{title}</div></Appear>
      <Appear t={t + 0.3}><div style={{ width: 160, height: 10, borderRadius: 5, background: WARM }} /></Appear>
      {sub && <Appear t={subT ?? t + 0.8}><div style={{ fontSize: 56, color: DIM }}>{sub}</div></Appear>}
    </div>
  </Screen>
);

// Typed text: a kicker, then a line that types itself out from time t, with a cursor that blinks once it is done.
// TYPE_CPS characters a second. Register the end of the typing as a build so the timing check holds it on screen:
//   const t1 = at("write");  add(start("first"), <S.Typed text={LINE1} t={t1} />);  cue(S.typedEnd(LINE1, t1));
export const TYPE_CPS = 28;
export const typedEnd = (text: string, t: number) => t + text.length / TYPE_CPS;
export const Typed: React.FC<{ kicker?: string; text: string; t: number; hi?: string; note?: string; noteT?: number }> = ({ kicker, text, t, hi, note, noteT }) => {
  const s = useSince(t);
  const n = s < 0 ? 0 : Math.min(text.length, Math.floor(s * TYPE_CPS));
  const done = n >= text.length;
  const cursor = s >= 0 && (!done || Math.floor((s - text.length / TYPE_CPS) * 2) % 2 === 0);
  // hi: a phrase in the text drawn in the accent color as it is typed.
  const shown = text.slice(0, n);
  const a = hi ? text.indexOf(hi) : -1;
  const [p0, p1, p2] = a >= 0 ? [shown.slice(0, a), shown.slice(a, a + hi!.length), shown.slice(a + hi!.length)] : [shown, "", ""];
  return (
    <Screen>
      <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", height: "100%", gap: 50 }}>
        {kicker && <Appear t={t - 0.8}><Kicker>{kicker}</Kicker></Appear>}
        <div style={{ fontSize: 84, fontWeight: 600, lineHeight: 1.2, maxWidth: 1560, minHeight: 210 }}>
          {p0}<span style={{ color: WARM }}>{p1}</span>{p2}
          <span style={{ display: "inline-block", width: 6, height: 84, marginLeft: 6, verticalAlign: "-12px", background: ICE, opacity: cursor ? 1 : 0 }} />
        </div>
        {note && <Appear t={noteT ?? typedEnd(text, t) + 0.3}><div style={{ fontSize: 52, color: DIM }}>{note}</div></Appear>}
      </div>
    </Screen>
  );
};

// A row of boxes that appear one by one, plus optional chips under them.
export const Flow: React.FC<{ kicker?: string; items: { text: string; t: number; hi?: boolean; small?: string }[]; chips?: { text: string; t: number }[]; bg?: string }> = ({ kicker, items, chips, bg }) => (
  <Screen bg={bg}>
    <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center", height: "100%", gap: 60 }}>
      {kicker && <Appear t={items[0].t}><Kicker>{kicker}</Kicker></Appear>}
      <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
        {items.map((it, i) => (
          <React.Fragment key={i}>
            {i > 0 && <Arrow t={it.t} />}
            <Appear t={it.t}><Box hi={it.hi ? WARM : undefined} style={{ fontSize: items.length > 3 ? 50 : 60 }}>{it.text}{it.small && <div style={{ fontSize: 40, fontWeight: 500, color: DIM, marginTop: 8 }}>{it.small}</div>}</Box></Appear>
          </React.Fragment>
        ))}
      </div>
      {chips && (
        <div style={{ display: "flex", gap: 22, flexWrap: "wrap", justifyContent: "center" }}>
          {chips.map((c, i) => <Appear key={i} t={c.t}><Chip color={ICE} style={{ fontSize: 44 }}>{c.text}</Chip></Appear>)}
        </div>
      )}
    </div>
  </Screen>
);

// Horizontal bars from zero, each growing when its number is spoken.
export const Bars: React.FC<{ kicker: string; title?: string; rows: { label: string; value: number; t: number; color: string }[]; bg?: string }> = ({ kicker, title, rows, bg }) => (
  <Screen bg={bg} dim={0.22}>
    <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", height: "100%", gap: 50 }}>
      <Kicker>{kicker}</Kicker>
      {title && <div style={{ fontSize: 64, fontWeight: 700 }}>{title}</div>}
      {rows.map((r, i) => <BarRow key={i} {...r} />)}
    </div>
  </Screen>
);
const BarRow: React.FC<{ label: string; value: number; t: number; color: string }> = ({ label, value, t, color }) => {
  const g = useGrow(t);
  const W = 1050;
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 36, opacity: useIn(t - 0.6) }}>
      <div style={{ width: 420, fontSize: 60, fontWeight: 700 }}>{label}</div>
      <div style={{ width: W, height: 110, background: "#1c2a36", borderRadius: 14, position: "relative" }}>
        <div style={{ width: W * (value / 100) * g, height: "100%", background: color, borderRadius: 14 }} />
        <div style={{ position: "absolute", left: W * (value / 100) * g + 22, top: 14, fontSize: 70, fontWeight: 800, color }}>{Math.round(value * g)}%</div>
      </div>
    </div>
  );
};

// A 0-100 axis with a shaded band (e.g. "best models score 45-70%").
export const Range: React.FC<{ kicker: string; label: string; lo: number; hi: number; t: number; note: string; noteT: number }> = ({ kicker, label, lo, hi, t, note, noteT }) => {
  const g = useGrow(t);
  const W = 1500;
  const mid = (lo + hi) / 2;
  const half = ((hi - lo) / 2) * g;
  return (
    <Screen>
      <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", height: "100%", gap: 70 }}>
        <Kicker>{kicker}</Kicker>
        <div style={{ position: "relative", width: W, height: 260 }}>
          <div style={{ position: "absolute", top: 120, width: W, height: 6, background: LINE }} />
          {[0, 25, 50, 75, 100].map((v) => (
            <div key={v} style={{ position: "absolute", left: (W * v) / 100 - 50, top: 190, width: 100, textAlign: "center", fontSize: 42, color: MUTE }}>{v}%</div>
          ))}
          <div style={{ position: "absolute", left: (W * (mid - half)) / 100, top: 80, width: (W * 2 * half) / 100, height: 86, background: WARM, borderRadius: 12 }} />
          <div style={{ position: "absolute", left: (W * lo) / 100, top: 0, fontSize: 52, fontWeight: 700, color: WARM, opacity: g }}>{label} &middot; {lo}&ndash;{hi}%</div>
        </div>
        <Appear t={noteT}><div style={{ fontSize: 56, color: ICE }}>{note} &rarr;</div></Appear>
      </div>
    </Screen>
  );
};

// Before vs after: a full bar, then a bar that shrinks to a shaded range (e.g. "40-60% fewer errors").
export const BeforeAfter: React.FC<{ kicker: string; chips?: { text: string; t: number }[]; before?: string; after?: string; result: string; t: number }> =
  ({ kicker, chips = [], before = "Before", after = "After", result, t }) => {
  const g = useGrow(t);
  const W = 1100;
  return (
    <Screen>
      <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", height: "100%", gap: 46 }}>
        <Kicker>{kicker}</Kicker>
        {chips.length > 0 && <div style={{ display: "flex", gap: 22 }}>{chips.map((c, i) => <Appear key={i} t={c.t}><Chip color={ICE} style={{ fontSize: 46 }}>{c.text}</Chip></Appear>)}</div>}
        <div style={{ height: 30 }} />
        <Appear t={t - 1.2}>
          <div style={{ display: "flex", alignItems: "center", gap: 36 }}>
            <div style={{ width: 360, fontSize: 54, fontWeight: 700, color: DIM }}>{before}</div>
            <div style={{ width: W, height: 100, background: MUTE, borderRadius: 12 }} />
          </div>
        </Appear>
        <Appear t={t - 0.4}>
          <div style={{ display: "flex", alignItems: "center", gap: 36 }}>
            <div style={{ width: 360, fontSize: 54, fontWeight: 700 }}>{after}</div>
            <div style={{ width: W, height: 100, position: "relative" }}>
              <div style={{ width: W * (1 - 0.6 * g), height: "100%", background: WARM, borderRadius: 12, opacity: 0.45 }} />
              <div style={{ position: "absolute", top: 0, width: W * (1 - 0.4 * g), height: "100%", background: WARM, borderRadius: 12, opacity: 0.45 }} />
            </div>
          </div>
        </Appear>
        <Appear t={t + 0.3}><div style={{ fontSize: 66, fontWeight: 800, color: WARM, marginLeft: 396 }}>{result}</div></Appear>
      </div>
    </Screen>
  );
};

// Diverging bars around zero (gains and drops, in points).
export const Diverging: React.FC<{ kicker: string; rows: { label: string; value: number; t: number }[]; note: string; noteT: number }> = ({ kicker, rows, note, noteT }) => (
  <Screen>
    <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", height: "100%", gap: 44 }}>
      <Kicker>{kicker}</Kicker>
      {rows.map((r, i) => <DivRow key={i} {...r} />)}
      <Appear t={noteT}><div style={{ fontSize: 58, color: ICE, marginTop: 20 }}>{note}</div></Appear>
    </div>
  </Screen>
);
const DivRow: React.FC<{ label: string; value: number; t: number }> = ({ label, value, t }) => {
  const g = useGrow(t);
  const U = 60; // px per point
  const zero = 520;
  const color = value < 0 ? RED : "#7d8fa1";
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 30 }}>
      <div style={{ width: 560, fontSize: 52, fontWeight: 700 }}>{label}</div>
      <div style={{ position: "relative", width: 1000, height: 96 }}>
        <div style={{ position: "absolute", left: zero, top: -14, width: 4, height: 124, background: DIM }} />
        <div style={{ position: "absolute", top: 0, height: 96, borderRadius: 10, background: color,
          left: value < 0 ? zero + value * U * g : zero + 4, width: Math.abs(value) * U * g }} />
        <div style={{ position: "absolute", top: 12, fontSize: 60, fontWeight: 800, color, opacity: g, whiteSpace: "nowrap",
          left: value < 0 ? zero + value * U - 230 : zero + value * U + 24 }}>{value > 0 ? `+${value}` : value} pts</div>
      </div>
    </div>
  );
};

// A grid of squares, some filling when a number is spoken ("30 of 50").
export const Waffle: React.FC<{ kicker: string; total: number; filled: number; tFill: number; label: string; labelT: number; cols?: number; size?: number }> = ({ kicker, total, filled, tFill, label, labelT, cols = 10, size = 82 }) => {
  const s = useSince(tFill);
  const shown = s < 0 ? 0 : Math.min(filled, Math.floor(s * 30));
  return (
    <Screen>
      <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", height: "100%", gap: 50 }}>
        <Kicker>{kicker}</Kicker>
        <div style={{ display: "grid", gridTemplateColumns: `repeat(${cols}, ${size}px)`, gap: 14 }}>
          {Array.from({ length: total }).map((_, i) => (
            <div key={i} style={{ width: size, height: size, borderRadius: 10, border: `4px solid ${i < shown ? ICE : LINE}`, background: i < shown ? ICE : "transparent" }} />
          ))}
        </div>
        <Appear t={labelT}><div style={{ fontSize: 60, fontWeight: 700 }}>{label}</div></Appear>
      </div>
    </Screen>
  );
};

// Squares multiplying from one count to another (e.g. 30 to a few hundred).
export const Grow: React.FC<{ kicker: string; from: number; to: number; t: number; label: string; labelT: number }> = ({ kicker, from, to, t, label, labelT }) => {
  const g = useGrow(t);
  const n = Math.round(from + (to - from) * g);
  return (
    <Screen>
      <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", height: "100%", gap: 40 }}>
        <Kicker>{kicker}</Kicker>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(30, 40px)", gap: 8 }}>
          {Array.from({ length: n }).map((_, i) => <div key={i} style={{ width: 40, height: 40, borderRadius: 6, background: i < from ? ICE : "#33465a" }} />)}
        </div>
        <Appear t={labelT}><div style={{ fontSize: 58, fontWeight: 700, color: WARM }}>{label}</div></Appear>
      </div>
    </Screen>
  );
};

// A returning step-by-step plan: the current step lights up, steps already covered stay in the cool color.
// Show it between chapters: <S.Roadmap steps={PLAN} current={2} t={at("second")} />
export const Roadmap: React.FC<{ steps: string[]; current: number; t: number; kicker?: string }> = ({ steps, current, t, kicker = "The plan" }) => {
  const p = useIn(t, 0.6);
  return (
    <Screen>
      <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", height: "100%", gap: 70 }}>
        <Kicker>{kicker}</Kicker>
        <div style={{ position: "relative", display: "flex", justifyContent: "space-between" }}>
          <div style={{ position: "absolute", top: 58, left: 60, right: 60, height: 6, background: LINE }} />
          {steps.map((s, i) => {
            const k = i + 1;
            const on = k === current;
            const done = k < current;
            const c = on ? WARM : done ? ICE : MUTE;
            return (
              <div key={i} style={{ width: 260, display: "flex", flexDirection: "column", alignItems: "center", gap: 26, zIndex: 1 }}>
                <div style={{ width: 120, height: 120, borderRadius: 60, background: on ? WARM : BG, border: `6px solid ${c}`, color: on ? BG : c,
                  display: "flex", alignItems: "center", justifyContent: "center", fontSize: 58, fontWeight: 800, transform: on ? `scale(${1 + 0.15 * p})` : undefined }}>{k}</div>
                <div style={{ fontSize: 40, fontWeight: on ? 800 : 600, color: on ? TEXT : c, textAlign: "center", lineHeight: 1.2 }}>{s}</div>
              </div>
            );
          })}
        </div>
      </div>
    </Screen>
  );
};

// A frozen frame of real footage with marks drawn on it (circle, dashed box, line), each on its cue. Coordinates are in the source image's pixels.
type Mark = { kind: "circle" | "dash" | "line" | "label"; x: number; y: number; w?: number; h?: number; x2?: number; y2?: number; text?: string; t: number; color?: string };
export const Annot: React.FC<{ img: string; iw: number; ih: number; marks: Mark[]; side?: { text: string; t: number; color?: string }[] }> = ({ img, iw, ih, marks, side }) => {
  const H = 1000;
  const k = H / ih;
  const W = iw * k;
  return (
    <AbsoluteFill style={{ background: BG, fontFamily: FONT, color: TEXT }}>
      <Img src={staticFile(img)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", filter: "blur(18px) brightness(.3)" }} />
      <div style={{ position: "absolute", left: 160, top: 40, width: W, height: H }}>
        <Img src={staticFile(img)} style={{ width: W, height: H, borderRadius: 18 }} />
        <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
          {marks.map((m, i) => <MarkSvg key={i} m={m} k={k} />)}
        </svg>
      </div>
      <div style={{ position: "absolute", left: 160 + W + 90, right: 120, top: 0, bottom: 0, display: "flex", flexDirection: "column", justifyContent: "center", gap: 40 }}>
        {side?.map((s, i) => <Appear key={i} t={s.t}><div style={{ fontSize: 66, fontWeight: 700, color: s.color ?? TEXT }}>{s.text}</div></Appear>)}
      </div>
    </AbsoluteFill>
  );
};
const MarkSvg: React.FC<{ m: Mark; k: number }> = ({ m, k }) => {
  const p = useIn(m.t, 0.5);
  const c = m.color ?? WARM;
  if (m.kind === "circle") {
    const r = ((m.w ?? 100) * k) / 2;
    const len = 2 * Math.PI * r;
    return <circle cx={m.x * k} cy={m.y * k} r={r} fill="none" stroke={c} strokeWidth={10} strokeDasharray={len} strokeDashoffset={len * (1 - p)} />;
  }
  if (m.kind === "dash") {
    return <rect x={m.x * k} y={m.y * k} width={(m.w ?? 100) * k} height={(m.h ?? 50) * k} rx={16} fill="none" stroke={c} strokeWidth={9} strokeDasharray="22 16" opacity={p} />;
  }
  if (m.kind === "line") {
    return <line x1={m.x * k} y1={m.y * k} x2={(m.x + ((m.x2 ?? m.x) - m.x) * p) * k} y2={(m.y + ((m.y2 ?? m.y) - m.y) * p) * k} stroke={c} strokeWidth={12} strokeLinecap="round" />;
  }
  return null;
};

// A checklist of what exists, then the one piece that doesn't.
export const Checks: React.FC<{ items: { text: string; t: number }[]; hi: { text: string; sub: string; t: number } }> = ({ items, hi }) => (
  <Screen>
    <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 150, height: "100%" }}>
      <div style={{ display: "flex", flexDirection: "column", gap: 34 }}>
        {items.map((it, i) => <Appear key={i} t={it.t}><div style={{ fontSize: 72, fontWeight: 600 }}><span style={{ color: GREEN }}>&#10003;</span>&nbsp; {it.text}</div></Appear>)}
      </div>
      <Appear t={hi.t}><Box hi={WARM} style={{ fontSize: 80, padding: "60px 70px" }}>{hi.text}<div style={{ fontSize: 42, fontWeight: 500, color: DIM, marginTop: 14 }}>{hi.sub}</div></Box></Appear>
    </div>
  </Screen>
);

// Empty checkboxes: what something will be judged on (never filled in).
export const Score: React.FC<{ kicker: string; items: { text: string; t: number }[]; bg?: string }> = ({ kicker, items, bg }) => (
  <Screen bg={bg} dim={0.28}>
    <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", height: "100%", gap: 50 }}>
      <Kicker>{kicker}</Kicker>
      {items.map((it, i) => (
        <Appear key={i} t={it.t}><div style={{ fontSize: 76, fontWeight: 700, display: "flex", alignItems: "center", gap: 40 }}>
          <div style={{ width: 80, height: 80, border: `7px solid ${ICE}`, borderRadius: 12 }} />{it.text}</div></Appear>
      ))}
    </div>
  </Screen>
);

// A gauge with no needle: a number nobody has measured yet.
export const Gauge: React.FC<{ t: number; label: string; labelT: number; bg?: string }> = ({ t, label, labelT, bg }) => {
  const p = useIn(t, 1);
  const R = 300;
  const len = Math.PI * R;
  return (
    <Screen bg={bg} dim={0.25}>
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", height: "100%", gap: 30 }}>
        <svg width={2 * R + 60} height={R + 60}>
          <path d={`M 30 ${R + 30} A ${R} ${R} 0 0 1 ${2 * R + 30} ${R + 30}`} fill="none" stroke={LINE} strokeWidth={40} strokeLinecap="round" />
          <path d={`M 30 ${R + 30} A ${R} ${R} 0 0 1 ${2 * R + 30} ${R + 30}`} fill="none" stroke={WARM} strokeWidth={40} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - p)} opacity={0.25} />
          <text x={R + 30} y={R + 10} textAnchor="middle" fontSize={150} fontWeight={800} fill={WARM} fontFamily={FONT}>?</text>
        </svg>
        <Appear t={labelT}><div style={{ fontSize: 66, fontWeight: 800 }}>{label}</div></Appear>
      </div>
    </Screen>
  );
};

// Two blocks joining: what you have, and the one missing piece sliding in next to it.
export const Join: React.FC<{ kicker: string; have: string; piece: string; pieceSub?: string; t: number; tAsk: number }> = ({ kicker, have, piece, pieceSub, t, tAsk }) => {
  const g = useGrow(tAsk);
  return (
    <Screen>
      <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", height: "100%", gap: 70 }}>
        <Appear t={t}><Kicker>{kicker}</Kicker></Appear>
        <div style={{ position: "relative", height: 380 }}>
          <Appear t={t} style={{ position: "absolute", left: 80, top: 40 }}><Box style={{ width: 700, minHeight: 300, boxSizing: "border-box", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 70 }}>{have}</Box></Appear>
          <Appear t={tAsk - 0.4} style={{ position: "absolute", top: 40, left: 1500 - g * 700 }}>
            <Box hi={WARM} style={{ width: 600, minHeight: 300, boxSizing: "border-box", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", fontSize: 58 }}>{piece}{pieceSub && <div style={{ fontSize: 40, color: DIM, fontWeight: 500, marginTop: 10 }}>{pieceSub}</div>}</Box>
          </Appear>
        </div>
      </div>
    </Screen>
  );
};

// A greyed block waiting behind conditions ("only if ... and ...").
export const Gate: React.FC<{ block: string; blockSub?: string; t: number; conds: { text: string; t: number }[] }> = ({ block, blockSub, t, conds }) => (
  <Screen>
    <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "100%", gap: 110 }}>
      <Appear t={t}><Box style={{ width: 620, minHeight: 420, boxSizing: "border-box", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: DIM, borderStyle: "dashed", fontSize: 64 }}>{block}{blockSub && <div style={{ fontSize: 42, fontWeight: 500, marginTop: 14 }}>{blockSub}</div>}</Box></Appear>
      <div style={{ display: "flex", flexDirection: "column", gap: 40 }}>
        <Appear t={conds[0].t - 0.3}><div style={{ fontSize: 52, color: ICE, fontWeight: 700 }}>Only if</div></Appear>
        {conds.map((c, i) => <Appear key={i} t={c.t}>{i > 0 && <div style={{ fontSize: 46, color: ICE, fontWeight: 700, margin: "0 0 18px 8px" }}>and</div>}<Chip color={WARM} style={{ fontSize: 52 }}>{c.text}</Chip></Appear>)}
      </div>
    </div>
  </Screen>
);

// Short centered statement over a darkened photo or frame.
export const Statement: React.FC<{ kicker?: string; text: string; sub?: string; t: number; subT?: number; bg?: string; color?: string }> = ({ kicker, text, sub, t, subT, bg, color = TEXT }) => (
  <Screen bg={bg} dim={0.28}>
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", height: "100%", gap: 40, textAlign: "center" }}>
      {kicker && <Appear t={t}><Kicker>{kicker}</Kicker></Appear>}
      <Appear t={t}><div style={{ fontSize: 104, fontWeight: 800, color, lineHeight: 1.1 }}>{text}</div></Appear>
      {sub && <Appear t={subT ?? t + 0.8}><div style={{ fontSize: 56, color: ICE }}>{sub}</div></Appear>}
    </div>
  </Screen>
);

export const Black: React.FC = () => <AbsoluteFill style={{ background: BG }} />;
export { PANEL };


// A wall of thumbnails appearing one by one (paths in public/, e.g. "img/t1.jpg"), with chips under it.
export const ThumbGrid: React.FC<{ imgs: string[]; t: number; chips?: { text: string; t: number }[]; cols?: number }> = ({ imgs, t, chips = [], cols = 10 }) => (
  <Screen>
    <div style={{ display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center", height: "100%", gap: 40 }}>
      <div style={{ display: "grid", gridTemplateColumns: `repeat(${cols}, 150px)`, gap: 12 }}>
        {imgs.map((src, i) => (
          <Appear key={i} t={t + i * 0.07}><Img src={staticFile(src)} style={{ width: 150, height: 200, objectFit: "cover", borderRadius: 10 }} /></Appear>
        ))}
      </div>
      <div style={{ display: "flex", gap: 24 }}>{chips.map((c, i) => <Appear key={i} t={c.t}><Chip color={ICE}>{c.text}</Chip></Appear>)}</div>
    </div>
  </Screen>
);

// A photo with a slow push-in and a short statement over a darkened lower half.
export const PhotoStatement: React.FC<{ src: string; dur: number; kicker?: string; text: string; sub?: string; t: number; subT?: number }> = ({ src, dur, kicker, text, sub, t, subT }) => (
  <Photo src={src} dur={dur} dim={0.55}>
    <AbsoluteFill style={{ background: "linear-gradient(transparent 35%, rgba(8,12,16,.88))" }} />
    <AbsoluteFill style={{ justifyContent: "flex-end", padding: "0 150px 120px", fontFamily: FONT, gap: 24 }}>
      {kicker && <Appear t={t}><Kicker>{kicker}</Kicker></Appear>}
      <Appear t={t}><div style={{ fontSize: 96, fontWeight: 800, lineHeight: 1.1 }}>{text}</div></Appear>
      {sub && <Appear t={subT ?? t + 0.8}><div style={{ fontSize: 56, color: ICE }}>{sub}</div></Appear>}
    </AbsoluteFill>
  </Photo>
);

// A photo with only a small kicker chip (sets the scene before a chart).
export const PhotoChip: React.FC<{ src: string; dur: number; chip: string; t: number; rate?: number }> = ({ src, dur, chip, t, rate }) => (
  <Photo src={src} dur={dur} dim={0.8} rate={rate}>
    <AbsoluteFill style={{ justifyContent: "flex-end", padding: 90, fontFamily: FONT }}>
      <Appear t={t}><Chip color={ICE}>{chip}</Chip></Appear>
    </AbsoluteFill>
  </Photo>
);

// Three photos side by side, each appearing when it is named.
export const Triptych: React.FC<{ items: { src: string; label: string; t: number; pos?: string; bright?: number; rate?: number }[]; kicker: string; kickerT: number }> = ({ items, kicker, kickerT }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: BG, fontFamily: FONT, color: TEXT, flexDirection: "row", gap: 10 }}>
      {items.map((it, i) => (
        <Appear key={i} t={it.t} style={{ flex: 1, height: "100%", overflow: "hidden", position: "relative" }}>
          <Pic src={it.src} rate={it.rate} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: it.pos ?? "50% 50%", transform: `scale(${it.src.endsWith(".mp4") ? 1 : 1 + f / 3000})`, filter: `brightness(${it.bright ?? 0.8})` }} />
          <div style={{ position: "absolute", left: 30, bottom: 60 }}><Chip color={ICE}>{it.label}</Chip></div>
        </Appear>
      ))}
      <AbsoluteFill style={{ padding: "70px 0 0 0", alignItems: "center" }}>
        <Appear t={kickerT}><div style={{ background: "rgba(8,12,16,.85)", padding: "18px 36px", borderRadius: 16, fontSize: 60, fontWeight: 800 }}>{kicker}</div></Appear>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// A vertical frame from a real clip, held still on its own blurred copy, with a chip.
export const Frame: React.FC<{ img: string; chip: string; t: number; color?: string }> = ({ img, chip, t, color = WARM }) => (
  <AbsoluteFill style={{ background: BG, fontFamily: FONT, color: TEXT, alignItems: "center", justifyContent: "center" }}>
    <Img src={staticFile(img)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", filter: "blur(18px) brightness(.35)" }} />
    <Img src={staticFile(img)} style={{ height: 1000, borderRadius: 18, position: "relative" }} />
    <AbsoluteFill style={{ justifyContent: "flex-end", padding: 90 }}><Appear t={t}><Chip color={color}>{chip}</Chip></Appear></AbsoluteFill>
  </AbsoluteFill>
);
