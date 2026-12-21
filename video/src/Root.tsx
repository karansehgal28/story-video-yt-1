import React from "react";
import { Composition } from "remotion";
import { BridgeShort, BRIDGE_FRAMES } from "./videos/bridge/Bridge";
import { PigWarShort, PIGWAR_FRAMES } from "./videos/pigwar/PigWar";
import { Flight1Short, Flight2Short, FLIGHT1_FRAMES, FLIGHT2_FRAMES } from "./videos/flight/Flight";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Flight1Short" component={Flight1Short} durationInFrames={FLIGHT1_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="Flight2Short" component={Flight2Short} durationInFrames={FLIGHT2_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="PigWarShort" component={PigWarShort} durationInFrames={PIGWAR_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="BridgeShort" component={BridgeShort} durationInFrames={BRIDGE_FRAMES} fps={30} width={1080} height={1920} />
  </>
);
