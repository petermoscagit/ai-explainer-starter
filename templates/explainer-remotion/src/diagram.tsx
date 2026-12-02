// Building blocks for a returning process diagram that doesn't look like a slide (a common complaint about code-built
// diagrams: lots of empty space and boxes, like a video of a bad slide). Rules (EXPLAINER-VISUALS.md, "Screens and diagrams"):
// - The whole diagram is on screen from its first appearance, with the parts not spoken yet as faint ghosts. Each
//   return lights the next part. No corner of boxes with two thirds of the frame empty.
// - Every card has an icon (an SVG in public/icons/), a short title and at most a short sub-label: no semicolons.
// - Cards in a column are one fixed size and evenly spaced (computed, not hand-placed); the layout check flags text
//   that overflows a card and cards that overlap.
// - One connector style: elbow lines into a shared trunk, small arrowheads that touch the target's edge.
// - Depth behind it: a blurred, darkened screenshot of the product under the backdrop, not a flat background.
// - Inside the graphics-safe area (EBU R 95: 96 x 54 px at 1080p). Nothing moves except builds on their cue.
import React from "react";
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { BG, DIM, FONT, FPS, ICE, LINE, PANEL, SLIDE_BG, SceneStart, TEXT, WARM } from "./ui";

export const GHOST = 0.16;   // opacity of parts not spoken yet

// 0 before t (or GHOST when ghosted), 1 after t, fading over 0.5 s. t undefined = not in this diagram.
export const useState01 = (t: number | undefined, ghost = true) => {
  const now = useCurrentFrame() / FPS + React.useContext(SceneStart);
  if (t === undefined) return ghost ? GHOST : 0;   // part of the diagram, not spoken yet
  const p = interpolate(now - t, [0, 0.5], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return ghost ? GHOST + (1 - GHOST) * p : p;
};
export const useLit = (t: number | undefined) => {
  const now = useCurrentFrame() / FPS + React.useContext(SceneStart);
  return t !== undefined && now >= t;
};

export const DiagramStage: React.FC<{ bg?: string; children: React.ReactNode }> = ({ bg, children }) => (
  <AbsoluteFill style={{ background: BG, fontFamily: FONT, color: TEXT }}>
    {bg && <Img src={staticFile(bg)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", filter: "blur(16px) brightness(.55) saturate(.85)", transform: "scale(1.08)" }} />}
    {SLIDE_BG && <Img src={staticFile(SLIDE_BG)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", opacity: bg ? 0.55 : 1 }} />}
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,.45) 100%)" }} />
    {children}
  </AbsoluteFill>
);

export type CardBox = { x: number; y: number; w: number; h: number };
export const Card: React.FC<{ box: CardBox; icon: string; title: string; sub?: string; o: number; lit?: boolean; big?: boolean; children?: React.ReactNode }> =
  ({ box, icon, title, sub, o, lit, big, children }) => (
  <div style={{ position: "absolute", left: box.x, top: box.y, width: box.w, height: box.h, boxSizing: "border-box", opacity: o,
    border: `4px solid ${lit ? WARM : LINE}`, background: PANEL, borderRadius: 20,
    boxShadow: lit ? `0 0 0 6px ${WARM}1f, 0 16px 40px rgba(0,0,0,.35)` : "0 16px 40px rgba(0,0,0,.35)",
    display: "flex", flexDirection: big ? "column" : "row", alignItems: "center", justifyContent: big ? "center" : "flex-start",
    gap: big ? 10 : 20, padding: big ? "16px 18px" : "0 22px", textAlign: big ? "center" : "left" }}>
    <Img src={staticFile(`icons/${icon}.svg`)} style={{ width: big ? 72 : 60, height: big ? 72 : 60, flexShrink: 0 }} />
    <div style={{ minWidth: 0 }}>
      <div style={{ fontSize: big ? 42 : 34, fontWeight: 700, lineHeight: 1.1, color: lit ? WARM : TEXT, whiteSpace: "nowrap" }}>{title}</div>
      {sub && <div style={{ fontSize: 23, lineHeight: 1.25, color: DIM, marginTop: 6 }}>{sub}</div>}
      {children}
    </div>
  </div>
);

// Elbow connectors: from each source's right edge to a shared trunk, then one arrow into the target's left edge
// (fan-in), or from one source to a trunk and into each target (fan-out). Arrowheads end on the target's edge.
const HEAD = 14;
const head = (x: number, y: number, color: string) => <path d={`M ${x - HEAD} ${y - HEAD * 0.6} L ${x} ${y} L ${x - HEAD} ${y + HEAD * 0.6} Z`} fill={color} />;
export const FanIn: React.FC<{ from: { x: number; y: number; o: number }[]; trunkX: number; to: { x: number; y: number }; o: number; color?: string }> = ({ from, trunkX, to, o, color = ICE }) => {
  const ys = from.map((f) => f.y);
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
      {from.map((f, i) => <path key={i} d={`M ${f.x} ${f.y} H ${trunkX}`} stroke={color} strokeWidth={4} fill="none" opacity={f.o} />)}
      <path d={`M ${trunkX} ${Math.min(...ys, to.y)} V ${Math.max(...ys, to.y)}`} stroke={color} strokeWidth={4} fill="none" opacity={o} strokeLinecap="round" />
      <g opacity={o}><path d={`M ${trunkX} ${to.y} H ${to.x - 2}`} stroke={color} strokeWidth={4} />{head(to.x, to.y, color)}</g>
    </svg>
  );
};
export const FanOut: React.FC<{ from: { x: number; y: number }; trunkX: number; to: { x: number; y: number; o: number }[]; o: number; color?: string }> = ({ from, trunkX, to, o, color = ICE }) => {
  const ys = to.map((t) => t.y);
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
      <path d={`M ${from.x} ${from.y} H ${trunkX}`} stroke={color} strokeWidth={4} opacity={o} />
      <path d={`M ${trunkX} ${Math.min(...ys, from.y)} V ${Math.max(...ys, from.y)}`} stroke={color} strokeWidth={4} fill="none" opacity={o} strokeLinecap="round" />
      {to.map((t, i) => <g key={i} opacity={t.o}><path d={`M ${trunkX} ${t.y} H ${t.x - 2}`} stroke={color} strokeWidth={4} />{head(t.x, t.y, color)}</g>)}
    </svg>
  );
};
export const Straight: React.FC<{ a: { x: number; y: number }; b: { x: number; y: number }; o: number; label?: string; color?: string }> = ({ a, b, o, label, color = ICE }) => (
  <>
    <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, opacity: o }}>
      <path d={`M ${a.x} ${a.y} H ${b.x - 2}`} stroke={color} strokeWidth={4} />{head(b.x, b.y, color)}
    </svg>
    {label && <div style={{ position: "absolute", left: a.x, width: b.x - a.x, top: a.y - 44, textAlign: "center", fontSize: 24, color: DIM, opacity: o, whiteSpace: "nowrap" }}>{label}</div>}
  </>
);

// Evenly spaced column of fixed-size cards, centred on cy.
export const column = (n: number, x: number, w: number, h: number, gap: number, cy = 540): CardBox[] => {
  const total = n * h + (n - 1) * gap;
  return Array.from({ length: n }, (_, i) => ({ x, y: Math.round(cy - total / 2 + i * (h + gap)), w, h }));
};

// Camera for a returning diagram (a wide, shallow diagram held still for a whole video looks bland, a small diagram
// in a sea of background): each scene names a view (a rectangle of the diagram); the camera eases
// there over about 1 s from the previous scene's view, then holds dead still on whole pixels. A zoomed view is a
// soft-edged window inside the area between the chapter strip and the drawn captions, so no text is cut at the frame
// edge; the layout check skips text outside the window ([data-camera]). Pick views whose edges fall in empty space.
//   <Camera cam={{ from: VIEW_WHOLE, to: VIEW_LEFT, t: sceneStart }}>...diagram...</Camera>
export type View = { x: number; y: number; w: number; h: number };
export const CAMERA_AREA = { x: 96, y: 110, w: 1728, h: 790 };
export type Cam = { to: View; from?: View; t?: number };
const fit = (v: View) => {
  const A = CAMERA_AREA, s = Math.min(A.w / v.w, A.h / v.h), W = v.w * s, H = v.h * s;
  const X = A.x + (A.w - W) / 2, Y = A.y + (A.h - H) / 2;
  return { s, X, Y, W, H, tx: X - v.x * s, ty: Y - v.y * s };
};
export const Camera: React.FC<{ cam: Cam; children: React.ReactNode }> = ({ cam, children }) => {
  const now = useCurrentFrame() / FPS + React.useContext(SceneStart);
  const to = fit(cam.to), from = cam.from && cam.t !== undefined ? fit(cam.from) : to;
  const lin = cam.from && cam.t !== undefined ? Math.min(1, Math.max(0, (now - cam.t) / 1.0)) : 1;
  const k = lin < 0.5 ? 4 * lin ** 3 : 1 - (-2 * lin + 2) ** 3 / 2;
  const L = (a: number, b: number) => a + (b - a) * k;
  const r = (x: number) => (k >= 1 ? Math.round(x) : x);
  const s = L(from.s, to.s), X = L(from.X, to.X), Y = L(from.Y, to.Y), W = L(from.W, to.W), H = L(from.H, to.H);
  const soft = W < CAMERA_AREA.w - 2 ? "linear-gradient(to right, transparent 0, black 36px, black calc(100% - 36px), transparent 100%)" : undefined;
  return (
    <div data-camera style={{ position: "absolute", left: r(X), top: r(Y), width: r(W), height: r(H), overflow: "hidden", WebkitMaskImage: soft, maskImage: soft }}>
      <div style={{ position: "absolute", left: r(L(from.tx, to.tx) - X), top: r(L(from.ty, to.ty) - Y), width: 1920, height: 1080, transform: `scale(${s})`, transformOrigin: "0 0" }}>{children}</div>
    </div>
  );
};
