// Your look. Every value here is a PLACEHOLDER: a neutral dark palette that works as is. Change it to your own
// colors (6-digit hex, like "#0e141b"), and add a logo if you want one on the end card. ui.tsx reads these values;
// no other file needs to change.
//
// Colors carry a meaning, so keep the roles even when you change the values:
// - accent: the one point that matters in a scene (a highlighted box, the current step)
// - cool:   supporting emphasis (arrows, chips, steps already covered)
// - text, dim, mute: main text, secondary text, and parts not spoken yet
export const BRAND = {
  name: "Your Name",            // PLACEHOLDER: not shown anywhere unless you pass it to EndCard (line or byline)
  logo: null as string | null,  // PLACEHOLDER: e.g. "brand/logo.svg" (a file you put in public/brand/), shown on the end card
  backdrop: null as string | null,   // PLACEHOLDER: e.g. "brand/backdrop.png", a 1920x1080 image behind every text screen
  colors: {
    bg: "#0e141b",      // PLACEHOLDER: background
    panel: "#16212c",   // PLACEHOLDER: boxes and cards
    line: "#34506a",    // PLACEHOLDER: box borders and connector lines
    text: "#ffffff",
    dim: "#b9c6d2",
    mute: "#8597a8",
    cool: "#8fd3ff",    // PLACEHOLDER: supporting emphasis
    accent: "#ffb15c",  // PLACEHOLDER: the point that matters
    good: "#63d17a",    // check marks
    bad: "#ff7b7b",     // the odd one out, a drop
  },
  // Font: IBM Plex Sans from Google Fonts (open license), loaded in ui.tsx. To use another Google font, change the
  // import in ui.tsx (any font in @remotion/google-fonts works). For a font file you own, see the README.
};
