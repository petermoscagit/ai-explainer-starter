// A real screenshot or PDF page, with camera moves onto regions and highlights, each on its spoken word.
// Craft rules (EXPLAINER-VISUALS.md, "Screens and diagrams"):
// - Nothing moves on a held screen. The camera moves only on a cue (eased over 1.1 s), then holds dead still:
//   a slow continuous push made fine lines and outlines shimmer ("wobble").
// - Only the part being talked about is shown: the view is a window fitted inside the graphics-safe area (EBU R 95:
//   5% in from each edge), with soft edges where it cuts through the screen. Showing the whole screenshot around a
//   zoom put app text against the frame edge, cut mid-word (QuickTime's title bar also covers the top edge).
// - Highlights are solid outlines with a spotlight (the rest of the screen dimmed), not dashed boxes. One at a
//   time: a new highlight replaces the last, unless the last has keep: true (a list of flags lit one by one).
// - Chips sit on a dark band at the bottom so they never sit on top of app text.
// Views and highlights are in the image's own pixels. `overlay` draws in image pixels too (e.g. a file being dropped).
import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Appear, BG, Chip, DIM, FONT, FPS, ICE, MUTE, SceneStart, TEXT, WARM, useIn } from "./ui";

export const W = 1920, H = 1080;
export const SAFE_X = 96, SAFE_Y = 54;   // EBU R 95 graphics-safe margins at 1080p

export type Rect = { x: number; y: number; w: number; h: number };
export type View = Rect & { t: number };
export type Mark = Rect & { t: number; keep?: boolean };

const overlaps = (a: Rect, b: Rect) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;

// The camera: where the image sits on the frame at narration time `now`.
const useCamera = (iw: number, ih: number, views: View[]) => {
  const frame = useCurrentFrame();
  const sceneStart = React.useContext(SceneStart);
  const now = frame / FPS + sceneStart;
  const vs: View[] = [{ x: 0, y: 0, w: iw, h: ih, t: -1 }, ...views];
  let i = 0;
  vs.forEach((v, k) => { if (now >= v.t) i = k; });
  const cur = vs[i], prev = vs[Math.max(0, i - 1)];
  // A view cued at or before the scene's start is where the scene opens: no zoom from the whole screenshot at a cut
  // (a zoom out and back in right at a cut feels jerky).
  const p = i === 0 || cur.t <= sceneStart + 0.05 ? 1 : interpolate(now - cur.t, [0, 1.1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const lerp = (a: number, b: number) => a + (b - a) * p;
  const v = { x: lerp(prev.x, cur.x), y: lerp(prev.y, cur.y), w: lerp(prev.w, cur.w), h: lerp(prev.h, cur.h) };
  // Fit between the progress strip (top 112) and the caption band (900): a full-height fit put app text under both.
  const s = Math.min((W - 2 * SAFE_X) / v.w, (900 - 112) / v.h);
  const still = p >= 1;
  const r = (n: number) => (still ? Math.round(n) : n);   // whole pixels once the camera has stopped
  return { s, v, left: r(W / 2 - (v.x + v.w / 2) * s), top: r(506 - (v.y + v.h / 2) * s), now };
};

export const Capture: React.FC<{ img: string; iw: number; ih: number; views?: View[]; marks?: Mark[];
  chip?: string; chipT?: number; chip2?: string; chip2T?: number; overlay?: React.ReactNode }> =
  ({ img, iw, ih, views = [], marks = [], chip, chipT = 0, chip2, chip2T = 0, overlay }) => {
  const { s, v, left, top, now } = useCamera(iw, ih, views);
  // Each highlight fades in on its cue and out when a later, overlapping one arrives.
  const vis = marks.map((m, k) => {
    const on = interpolate(now - m.t, [0, 0.4], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const g = 24 / s;   // with keep, highlights closer than this still replace each other (touching outlines looked like box-in-box)
    const next = marks.find((n, j) => j > k && n.t > m.t && (!m.keep || overlaps({ x: m.x - g, y: m.y - g, w: m.w + 2 * g, h: m.h + 2 * g }, n)));
    const off = next ? interpolate(now - next.t, [0, 0.4], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
    return on * off;
  });
  const spot = Math.max(0, ...vis);
  const id = "spot" + React.useId().replace(/[^a-zA-Z0-9]/g, "");   // unique per scene: two scenes overlap in a crossfade
  const pad = 10 / s;   // 10 screen pixels around each highlight
  // The window: the current view on screen. Its edges fade where it cuts through the screenshot (not at the image's own edge).
  const wx = left + v.x * s, wy = top + v.y * s, ww = v.w * s, wh = v.h * s;
  const F = 28, cut = (b: boolean) => (b ? `transparent 0, black ${F}px` : "black 0");
  const feather = `linear-gradient(to right, ${cut(v.x > 2)}, black calc(100% - ${F}px), ${v.x + v.w < iw - 2 ? "transparent" : "black"} 100%), ` +
    `linear-gradient(to bottom, ${cut(v.y > 2)}, black calc(100% - ${F}px), ${v.y + v.h < ih - 2 ? "transparent" : "black"} 100%)`;
  return (
    <AbsoluteFill style={{ background: BG, fontFamily: FONT, color: TEXT, overflow: "hidden" }}>
      <Img src={staticFile(`img/${img}`)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", filter: "blur(28px) brightness(.28)", transform: "scale(1.1)" }} />
      <div data-cut={`${v.x > 2 ? "l" : ""}${v.y > 2 ? "t" : ""}${v.x + v.w < iw - 2 ? "r" : ""}${v.y + v.h < ih - 2 ? "b" : ""}`} style={{ position: "absolute", left: wx, top: wy, width: ww, height: wh, boxShadow: "0 24px 70px rgba(0,0,0,.55)", borderRadius: 12, overflow: "hidden", WebkitMaskImage: feather, maskImage: feather, WebkitMaskComposite: "source-in", maskComposite: "intersect" }}>
      <div style={{ position: "absolute", left: left - wx, top: top - wy, width: iw * s, height: ih * s }}>
        <Img src={staticFile(`img/${img}`)} style={{ width: "100%", height: "100%", display: "block" }} />
        <svg width={iw * s} height={ih * s} viewBox={`0 0 ${iw} ${ih}`} style={{ position: "absolute", left: 0, top: 0 }}>
          <defs>
            <mask id={id}>
              <rect x={0} y={0} width={iw} height={ih} fill="white" />
              {marks.map((m, k) => <rect key={k} x={m.x - pad} y={m.y - pad} width={m.w + 2 * pad} height={m.h + 2 * pad} rx={12 / s} fill="black" opacity={vis[k]} />)}
            </mask>
          </defs>
          <rect x={0} y={0} width={iw} height={ih} fill="rgb(0,0,0)" opacity={0.5 * spot} mask={`url(#${id})`} />
          {marks.map((m, k) => <rect key={k} data-mark="1" x={m.x - pad} y={m.y - pad} width={m.w + 2 * pad} height={m.h + 2 * pad} rx={12 / s}
            fill="none" stroke={WARM} strokeWidth={4 / s} opacity={vis[k]} />)}
        </svg>
        {overlay && <div style={{ position: "absolute", left: 0, top: 0, width: iw, height: ih, transform: `scale(${s})`, transformOrigin: "0 0" }}>{overlay}</div>}
      </div>
      </div>
      {chip && <AbsoluteFill style={{ background: `linear-gradient(180deg, ${BG}00 70%, ${BG}f0 86%)`, opacity: useIn(chipT, 0.4) }} />}
      {chip && <AbsoluteFill style={{ justifyContent: "flex-end", padding: `0 ${SAFE_X}px ${SAFE_Y + 10}px` }}>
        <div style={{ display: "flex", gap: 24, flexWrap: "wrap" }}>
          <Appear t={chipT}><Chip color={WARM} style={{ fontSize: 42 }}>{chip}</Chip></Appear>
          {chip2 && <Appear t={chip2T}><Chip color={ICE} style={{ fontSize: 42 }}>{chip2}</Chip></Appear>}
        </div>
      </AbsoluteFill>}
    </AbsoluteFill>
  );
};

// Shows the action a line names ("drop in an org chart"): a file and a pointer move into a drop area on the real
// screen, then the area lights up. It draws the person's action only; it never changes what the app shows.
// Coordinates in the screenshot's pixels; `scale` sizes the file card for that screenshot's resolution.
export const FileDrop: React.FC<{ target: Rect; t: number; name: string; scale?: number }> = ({ target, t, name, scale = 2 }) => {
  const now = useCurrentFrame() / FPS + React.useContext(SceneStart);
  const p = interpolate(now - t, [0, 1.2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  const drop = interpolate(now - t, [1.2, 1.5], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const cw = 150 * scale, ch = 190 * scale;
  const tx = target.x + target.w / 2 - cw / 2, ty = target.y + target.h / 2 - ch / 2;
  const x = interpolate(p, [0, 1], [target.x + target.w + 160 * scale, tx]);
  const y = interpolate(p, [0, 1], [target.y + target.h + 80 * scale, ty]);
  const vis = interpolate(now - t, [0, 0.2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) * (1 - drop);
  return (
    <>
      <div style={{ position: "absolute", left: target.x, top: target.y, width: target.w, height: target.h, borderRadius: 14 * scale,
        border: `${3 * scale}px solid ${WARM}`, background: `${WARM}1a`, opacity: interpolate(now - t, [0.8, 1.2], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }), boxSizing: "border-box" }} />
      <div style={{ position: "absolute", left: x, top: y, width: cw, height: ch, opacity: vis, transform: `scale(${1 - drop * 0.15}) rotate(${(1 - p) * 6}deg)` }}>
        <svg width={cw} height={ch} viewBox="0 0 150 190">
          <rect x="2" y="2" width="146" height="186" rx="10" fill="white" stroke="#c9d6df" strokeWidth="2" />
          <rect x="55" y="22" width="40" height="18" rx="3" fill={MUTE} />
          <path d="M75 40 V54 M35 54 H115 M35 54 V66 M75 54 V66 M115 54 V66" stroke={MUTE} strokeWidth="3" fill="none" />
          <rect x="18" y="66" width="34" height="16" rx="3" fill={DIM} /><rect x="58" y="66" width="34" height="16" rx="3" fill={DIM} /><rect x="98" y="66" width="34" height="16" rx="3" fill={DIM} />
          <rect x="16" y="140" width="118" height="30" rx="6" fill={BG} />
          <text x="75" y="161" textAnchor="middle" fontSize="15" fontFamily="sans-serif" fill="white">{name}</text>
        </svg>
        <svg width={28 * scale} height={38 * scale} viewBox="0 0 28 38" style={{ position: "absolute", left: cw * 0.62, top: ch * 0.55 }}>
          <path d="M2 2 L2 30 L9 23 L14 35 L19 33 L14 21 L24 21 Z" fill="white" stroke={BG} strokeWidth="2" />
        </svg>
      </div>
    </>
  );
};
