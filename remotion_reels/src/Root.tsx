import React from "react";
import { Composition } from "remotion";
import { AlphaPulseReel, defaultReelProps, ReelProps } from "./AlphaPulseReel";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="AlphaPulseReel"
      component={AlphaPulseReel}
      durationInFrames={960}
      fps={30}
      width={1080}
      height={1920}
      defaultProps={defaultReelProps}
      calculateMetadata={({ props }) => {
        const frames = Math.max(300, Math.min(2400, Number(props.durationInFrames) || 960));
        return { durationInFrames: frames };
      }}
    />
  );
};
