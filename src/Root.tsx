import {Composition} from 'remotion';
import {HelloStudio} from './HelloStudio';
import {SantaReindeer} from './SantaReindeer';

export const Root: React.FC = () => (
  <>
  <Composition
    id="HelloStudio"
    component={HelloStudio}
    durationInFrames={120}
    fps={30}
    width={1080}
    height={1920}
  />
  <Composition
    id="SantaReindeer"
    component={SantaReindeer}
    durationInFrames={585}
    fps={30}
    width={1080}
    height={1920}
  />
  </>
);
