import React from "react";
import { Composition } from "remotion";
import { Explainer, END } from "./Video";

export const RemotionRoot: React.FC = () => (
  <Composition id="Explainer" component={Explainer} durationInFrames={Math.ceil(END * 30)} fps={30} width={1920} height={1080} />
);
