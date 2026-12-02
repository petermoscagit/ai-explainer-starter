// Captions drawn on the picture: one short phrase at a time, one line, white bold text in a soft dark rounded box,
// bottom centre above the safe-area edge, a quick fade between phrases. Off until `vv.py captions … --drawn <code folder>`
// writes src/captions.json (an empty list draws nothing). The switchable .srt track is still made either way.
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { FONT, FPS } from "./ui";
import CAPTIONS from "./captions.json";

type Cap = { start: number; end: number; text: string };
const CAPS = CAPTIONS as Cap[];
export const CAPTIONS_ON = CAPS.length > 0;
export const CAPTION_BAND = 170;   // px from the bottom of the 1080 frame kept clear of scene text (layout check)
const FADE = 0.12;

export const Captions: React.FC = () => {
  const t = useCurrentFrame() / FPS;
  const c = CAPS.find((x) => t >= x.start && t < x.end);
  if (!c) return null;
  const opacity = interpolate(t, [c.start, c.start + FADE, c.end - FADE, c.end], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 84, pointerEvents: "none" }}>
      <div data-caption style={{ opacity, fontFamily: FONT, fontSize: 38, fontWeight: 700, color: "#ffffff", lineHeight: 1.2,
        background: "rgba(0, 0, 0, 0.42)", borderRadius: 12, padding: "12px 26px", whiteSpace: "nowrap", maxWidth: 1728 }}>
        {c.text}
      </div>
    </AbsoluteFill>
  );
};
