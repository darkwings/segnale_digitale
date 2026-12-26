import React from 'react';
import {Composition, staticFile} from 'remotion';
import {Reel, Timeline} from './Reel';

export const Root: React.FC = () => (
  <Composition
    id="Reel"
    component={Reel}
    width={1080}
    height={1920}
    fps={30}
    durationInFrames={300}
    defaultProps={{timeline: null as unknown as Timeline}}
    calculateMetadata={async () => {
      const timeline: Timeline = await (await fetch(staticFile('timeline.json'))).json();
      const total = timeline.tim.reduce((a, b) => a + b, 0);
      return {durationInFrames: Math.ceil(total * 30), props: {timeline}};
    }}
  />
);
