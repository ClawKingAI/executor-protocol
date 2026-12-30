import {registerRoot, Still, Composition} from 'remotion';
import {Cover} from './Cover';
import {Count} from './Count';
import {Replay} from './Replay';
import count from '../count.json';
import replay from '../replay.json';

const Root = () => <>
  <Still id="Cover" component={Cover} width={1920} height={864}/>
  <Composition id="Count" component={Count} width={1920} height={1080}
    fps={count.fps} durationInFrames={count.duration * count.fps}/>
  <Composition id="Replay" component={Replay} width={1920} height={1080}
    fps={replay.fps} durationInFrames={replay.duration * replay.fps}/>
</>;
registerRoot(Root);
