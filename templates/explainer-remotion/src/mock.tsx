// Mock product screens built in code, for explaining a product when you have no footage and can't use screenshots.
// Rules (EXPLAINER-VISUALS.md, "Colour with a meaning, mock screens"):
// - Every label is a claim: page titles, field names and options come from the vendor's public docs page (cite it in the
//   picture plan) or stay generic ("Provider 1", "Model A", "Feature B"). No breadcrumb unless the docs show the same
//   navigation for the viewer's setup; otherwise keep it to the page name.
// - A form or dialog gets generic values filled in and about 3 s on screen; an empty form shown briefly reads as nothing.
// - The pointer moves on its cue (about 1 s), clicks, and stops at the control's edge, never over its label.
// - Windows sit between the chapter strip and the drawn captions (winY), so nothing touches either band.
//   <MockWindow h={520} title="Manage integration" crumb="Settings"> ... </MockWindow>
//   <Pointer x={…} y={…} t={at("bring your own key")} />
import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { DiagramStage } from "./diagram";
import { FONT, FPS, SceneStart } from "./ui";

// A light, generic app look. PLACEHOLDER colors: change them to suit the product you are showing.
export const UI = { bg: "#F4F6F8", text: "#1D2B36", mute: "#5B6B78", line: "#D5DCE2", accent: "#2F6FB0", bar: "#1E2A36",
  barDot: "#4A5A68", barText: "#D8E2EA", chipBg: "#E3EEF8", pressed: "#245A90" };
export const MOCK = { x: 210, w: 1500 };
export const winY = (h: number) => Math.round(120 + (780 - h) / 2);   // centred between the chapter strip and the captions
const useNow = () => useCurrentFrame() / FPS + React.useContext(SceneStart);
const ramp = (now: number, t: number, d = 0.5) => interpolate(now - t, [0, d], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

export const MockWindow: React.FC<{ h: number; title: string; crumb?: string; chip?: { text: string; t: number }; children: React.ReactNode }> = ({ h, title, crumb, chip, children }) => {
  const now = useNow();
  return (
    <DiagramStage>
      <div style={{ position: "absolute", left: MOCK.x, top: winY(h), width: MOCK.w, height: h, background: UI.bg, borderRadius: 18, overflow: "hidden", boxShadow: "0 30px 80px rgba(0,0,0,.5)", color: UI.text, fontFamily: FONT }}>
        <div style={{ height: 64, background: UI.bar, display: "flex", alignItems: "center", padding: "0 28px", gap: 14 }}>
          {[0, 1, 2].map((i) => <div key={i} style={{ width: 14, height: 14, borderRadius: 7, background: UI.barDot }} />)}
          <div style={{ marginLeft: 18, color: UI.barText, fontSize: 22, whiteSpace: "nowrap" }}>{crumb}</div>
        </div>
        <div style={{ padding: "26px 40px 0", display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <div style={{ fontSize: 40, fontWeight: 700, whiteSpace: "nowrap" }}>{title}</div>
          {chip && <div style={{ opacity: ramp(now, chip.t), fontSize: 22, fontWeight: 700, color: UI.bar, background: UI.chipBg, border: `2px solid ${UI.accent}`, borderRadius: 999, padding: "6px 18px", whiteSpace: "nowrap" }}>{chip.text}</div>}
        </div>
        <div style={{ position: "relative", padding: "20px 40px" }}>{children}</div>
      </div>
    </DiagramStage>
  );
};

// A pointer that glides to (x, y) in frame pixels over the second before t and clicks at t.
export const Pointer: React.FC<{ x: number; y: number; t: number; from?: { x: number; y: number } }> = ({ x, y, t, from = { x: 1500, y: 900 } }) => {
  const now = useNow();
  const p = interpolate(now - t, [-1.0, -0.1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const e = 1 - Math.pow(1 - p, 3);
  const px = from.x + (x - from.x) * e, py = from.y + (y - from.y) * e;
  const click = interpolate(now - t, [0, 0.45], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, pointerEvents: "none" }}>
      {now >= t && <circle cx={x} cy={y} r={10 + 30 * click} fill="none" stroke={UI.accent} strokeWidth={4} opacity={1 - click} />}
      <g transform={`translate(${px} ${py}) scale(${now >= t && now < t + 0.15 ? 0.9 : 1})`}>
        <path d="M0 0 L0 34 L9 26 L15 40 L21 37 L15 24 L27 24 Z" fill="#fff" stroke="#111" strokeWidth={2} strokeLinejoin="round" />
      </g>
    </svg>
  );
};

export const Field: React.FC<{ label: string; value: string; w?: number }> = ({ label, value, w = 640 }) => (
  <div style={{ width: w }}>
    <div style={{ fontSize: 20, color: UI.mute, marginBottom: 6 }}>{label}</div>
    <div style={{ fontSize: 25, border: `2px solid ${UI.line}`, borderRadius: 8, padding: "10px 14px", background: "#fff", whiteSpace: "nowrap", minHeight: 30 }}>{value}</div>
  </div>
);

export const Button: React.FC<{ text: string; pressed?: boolean; primary?: boolean }> = ({ text, pressed, primary = true }) => (
  <div style={{ display: "inline-block", fontSize: 24, fontWeight: primary ? 700 : 400, borderRadius: 8, padding: "10px 22px", whiteSpace: "nowrap",
    background: primary ? (pressed ? UI.pressed : UI.accent) : "#fff", color: primary ? "#fff" : UI.text, border: primary ? undefined : `2px solid ${UI.line}` }}>{text}</div>
);

// A list table; rows fade in from tRows, 0.3 s apart. Cells are strings, or true/false for a filled/empty dot.
export const MockTable: React.FC<{ cols: string[]; widths: number[]; rows: (string | boolean)[][]; tRows: number }> = ({ cols, widths, rows, tRows }) => {
  const now = useNow();
  const dot = (on: boolean) => <div style={{ width: 24, height: 24, borderRadius: 12, border: `3px solid ${UI.accent}`, background: on ? UI.accent : "transparent" }} />;
  return (
    <div style={{ background: "#fff", outline: `2px solid ${UI.line}`, borderRadius: 10 }}>
      <div style={{ display: "flex", padding: "16px 20px", borderBottom: `2px solid ${UI.line}`, fontSize: 21, color: UI.mute, fontWeight: 700 }}>
        {cols.map((c, i) => <div key={i} style={{ width: widths[i], whiteSpace: "nowrap" }}>{c}</div>)}
      </div>
      {rows.map((r, k) => (
        <div key={k} style={{ display: "flex", alignItems: "center", padding: "20px 20px", borderBottom: k < rows.length - 1 ? `2px solid ${UI.line}` : undefined, fontSize: 24, opacity: ramp(now, tRows + 0.3 * k, 0.4) }}>
          {r.map((c, i) => <div key={i} style={{ width: widths[i], whiteSpace: "nowrap", fontWeight: i === 0 ? 700 : 400 }}>{typeof c === "boolean" ? dot(c) : c}</div>)}
        </div>
      ))}
    </div>
  );
};
