// Shared look and small building blocks. The colors, logo and backdrop come from brand.ts (placeholders until you
// change them); the font is IBM Plex Sans from Google Fonts.
import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/google-fonts/IBMPlexSans";
import { BRAND } from "./brand";

const plex = loadFont("normal", { weights: ["400", "500", "600", "700"], subsets: ["latin"] });

export const FONT = plex.fontFamily;
export const DISPLAY = plex.fontFamily;   // headlines
export const MONO = plex.fontFamily;      // eyebrows (kickers), always caps

const C = BRAND.colors;
export const BG = C.bg;
export const PANEL = C.panel;
export const LINE = C.line;
export const TEXT = C.text;
export const DIM = C.dim;
export const MUTE = C.mute;
export const ICE = C.cool;      // supporting emphasis
export const WARM = C.accent;   // the point that matters
export const GREEN = C.good;
export const RED = C.bad;
export const SLIDE_BG = BRAND.backdrop ?? undefined;   // behind every Screen that has no photo of its own

export const FPS = 30;

// Scene context: absolute start of the current scene, so cues can be given in narration seconds.
export const SceneStart = React.createContext(0);

// Seconds since the narration reached absolute time t (negative = not yet).
export const useSince = (t: number) => {
  const frame = useCurrentFrame();
  const start = React.useContext(SceneStart);
  return frame / FPS - (t - start);
};

// 0 -> 1 over ~0.5 s once the narration reaches t.
export const useIn = (t: number, dur = 0.5) => {
  const s = useSince(t);
  return interpolate(s, [0, dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
};

// Springy 0 -> 1 for growing bars and shapes.
export const useGrow = (t: number) => {
  const frame = useCurrentFrame();
  const start = React.useContext(SceneStart);
  const { fps } = useVideoConfig();
  const f = frame - Math.round((t - start) * fps);
  return f < 0 ? 0 : spring({ frame: f, fps, config: { damping: 200 }, durationInFrames: 30 });
};

export const Screen: React.FC<{ children: React.ReactNode; bg?: string; dim?: number }> = ({ children, bg, dim = 0.3 }) => (
  <AbsoluteFill style={{ background: BG, fontFamily: FONT, color: TEXT }}>
    {!bg && SLIDE_BG && <Img src={staticFile(SLIDE_BG)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover" }} />}
    {bg && (
      <AbsoluteFill>
        <Img src={staticFile(bg)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: `blur(16px) brightness(${dim})`, transform: "scale(1.08)" }} />
      </AbsoluteFill>
    )}
    <AbsoluteFill style={{ padding: "110px 150px" }}>{children}</AbsoluteFill>
  </AbsoluteFill>
);

export const Kicker: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <div style={{ fontFamily: MONO, fontSize: 44, fontWeight: 600, letterSpacing: "0.06em", textTransform: "uppercase", color: ICE, ...style }}>{children}</div>
);

// Fades and lifts in at narration time t.
export const Appear: React.FC<{ t: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ t, children, style }) => {
  const p = useIn(t, 0.45);
  return <div style={{ opacity: p, transform: `translateY(${(1 - p) * 24}px)`, ...style }}>{children}</div>;
};

export const Box: React.FC<{ children: React.ReactNode; hi?: string; style?: React.CSSProperties }> = ({ children, hi, style }) => (
  <div style={{ border: `4px solid ${hi ?? LINE}`, color: hi ?? TEXT, background: PANEL, borderRadius: 24, padding: "34px 44px", fontSize: 58, fontWeight: 700, textAlign: "center", ...style }}>
    {children}
  </div>
);

export const Arrow: React.FC<{ t: number }> = ({ t }) => (
  <Appear t={t}><div style={{ fontSize: 80, color: ICE, fontWeight: 300, padding: "0 10px" }}>&rarr;</div></Appear>
);

// A small label chip, for lower thirds and annotations.
export const Chip: React.FC<{ children: React.ReactNode; color?: string; style?: React.CSSProperties }> = ({ children, color = WARM, style }) => (
  <div style={{ display: "inline-block", background: "rgba(10,15,20,.85)", border: `3px solid ${color}`, color, borderRadius: 16, padding: "14px 26px", fontSize: 50, fontWeight: 700, ...style }}>
    {children}
  </div>
);
