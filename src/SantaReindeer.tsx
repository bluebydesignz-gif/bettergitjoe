import {AbsoluteFill, Audio, Img, OffthreadVideo, continueRender, delayRender, interpolate, staticFile, useCurrentFrame} from 'remotion';
import gsap from 'gsap';

// Christmas reel for the Bandera shop. The graded, plate-blurred video comes from
// scripts/santa-reindeer/grade.py and the sound from scripts/santa-reindeer/mix.py.
const RED = '#E01B22';
const COND = 'SantaCond';
const BODY = 'SantaBody';
const SERIF = 'SantaSerif';
const f = (n: string) => staticFile(`santa/${n}`);

const handle = delayRender('fonts');
Promise.all(
  [
    new FontFace(COND, `url(${f('barlow-condensed-latin-900-normal.woff2')})`, {weight: '900'}),
    new FontFace(BODY, `url(${f('barlow-latin-800-normal.woff2')})`, {weight: '800'}),
    new FontFace(BODY, `url(${f('barlow-latin-900-normal.woff2')})`, {weight: '900'}),
    new FontFace(SERIF, `url(${f('instrument-serif-latin-400-italic.woff2')})`, {style: 'italic'}),
  ].map((face) => face.load().then((l) => document.fonts.add(l))),
).then(() => continueRender(handle));

const out = gsap.parseEase('expo.out');
const back = gsap.parseEase('back.out(2.2)');
const inn = gsap.parseEase('power3.in');
const clamp = (x: number) => Math.min(1, Math.max(0, x));
const useT = () => useCurrentFrame() / 30;

const SHADOW = '0 4px 10px rgba(0,0,0,.65), 0 10px 50px rgba(0,0,0,.7)';

type P = {
  at: number;
  end: number;
  size: number;
  font?: 'cond' | 'serif';
  mode?: 'slam' | 'rise' | 'left' | 'right';
  children: React.ReactNode;
  color?: string;
};

// One line of kinetic type. Slams overshoot and shake, others whip in with motion blur.
const Line: React.FC<P> = ({at, end, size, font = 'cond', mode = 'rise', children, color = '#fff'}) => {
  const t = useT();
  if (t < at - 0.001 || t >= end) return null;
  const p = clamp((t - at) / (mode === 'slam' ? 0.3 : 0.4));
  const e = out(p);
  const x = clamp((t - (end - 0.14)) / 0.14);
  const q = inn(x);
  let tf = '';
  if (mode === 'slam') {
    const d = Math.exp(-(t - at) * 11);
    tf = `translate(${Math.sin(t * 95) * 14 * d}px, ${Math.cos(t * 80) * 10 * d}px) scale(${1 + (1 - e) * 1.3})`;
  } else if (mode === 'rise') tf = `translateY(${(1 - e) * 90}px)`;
  else tf = `translateX(${(1 - e) * (mode === 'left' ? -700 : 700)}px) skewX(${(1 - e) * (mode === 'left' ? 18 : -18)}deg)`;
  const drift = 1 + (t - at) * 0.018;
  return (
    <div
      style={{
        fontFamily: font === 'cond' ? COND : SERIF,
        fontWeight: font === 'cond' ? 900 : 400,
        fontStyle: font === 'cond' ? 'normal' : 'italic',
        fontSize: size,
        lineHeight: font === 'cond' ? 0.88 : 1.02,
        letterSpacing: font === 'cond' ? '-0.01em' : 0,
        color,
        textShadow: SHADOW,
        whiteSpace: 'nowrap',
        opacity: clamp(p * 5) * (1 - q),
        filter: `blur(${(1 - e) * 16 + q * 10}px)`,
        transform: `${tf} scale(${drift + q * 0.08})`,
      }}
    >
      {children}
    </div>
  );
};

const Block: React.FC<{top: number; children: React.ReactNode}> = ({top, children}) => (
  <div style={{position: 'absolute', top, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>{children}</div>
);

const Veil: React.FC<{from: number; to: number; side: 'top' | 'bottom'; h: number; a?: number}> = ({from, to, side, h, a = 0.7}) => {
  const t = useT();
  const o = clamp((t - from) / 0.2) * clamp((to - t) / 0.15);
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        right: 0,
        [side]: 0,
        height: h,
        opacity: o,
        background: `linear-gradient(to ${side === 'top' ? 'bottom' : 'top'}, rgba(5,8,16,${a}), rgba(5,8,16,${a * 0.75}) 50%, rgba(5,8,16,0))`,
      }}
    />
  );
};

const Logo: React.FC = () => {
  const t = useT();
  const pop = back(clamp((t - 0.05) / 0.45));
  const grow = gsap.parseEase('back.out(1.4)')(clamp((t - 14) / 0.6));
  const w = 430 + grow * 170;
  const beat = Math.exp(-(((t % 2) + 2) % 2) * 7) * 0.03;
  const fade = interpolate(t, [19.15, 19.45], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  // light sweep on the logo, once at the top and once in the finale
  const sweep = t < 7 ? (t - 0.7) / 0.8 : (t - 14.7) / 0.9;
  return (
    <div style={{position: 'absolute', top: 108, left: 540 - w / 2, width: w, height: w / 2, opacity: fade, transform: `scale(${pop * (1 + beat)})`}}>
      <Img src={f('logo.png')} style={{width: '100%', filter: 'brightness(1.12) drop-shadow(0 0 1.5px rgba(255,255,255,.95)) drop-shadow(0 0 1.5px rgba(255,255,255,.7)) drop-shadow(0 4px 16px rgba(0,0,0,.85))'}} />
      {sweep > 0 && sweep < 1 ? (
        <div
          style={{
            position: 'absolute',
            inset: 0,
            WebkitMaskImage: `url(${f('logo.png')})`,
            WebkitMaskSize: '100% 100%',
            background: `linear-gradient(110deg, transparent ${sweep * 140 - 35}%, rgba(255,255,255,.85) ${sweep * 140 - 20}%, transparent ${sweep * 140 - 5}%)`,
          }}
        />
      ) : null}
    </div>
  );
};

const Cta: React.FC = () => {
  const t = useT();
  if (t < 16.4) return null;
  const e = (d: number) => back(clamp((t - 16.5 - d) / 0.45));
  const o = (d: number) => clamp((t - 16.5 - d) / 0.12);
  const fade = clamp((19.45 - t) / 0.3);
  const press = Math.exp(-Math.pow((t - 18.02) / 0.07, 2));
  const ring = clamp((t - 18.02) / 0.7);
  const shine = ((t - 17.2) % 1.1) / 0.7;
  return (
    <div style={{position: 'absolute', top: 1195, left: 0, right: 0, textAlign: 'center', opacity: fade, color: '#fff', textShadow: SHADOW}}>
      <div style={{fontFamily: SERIF, fontStyle: 'italic', fontSize: 66, lineHeight: 1, opacity: o(0), transform: `translateY(${(1 - e(0)) * 50}px)`}}>
        Visit our website for a
      </div>
      <div style={{fontFamily: COND, fontWeight: 900, fontSize: 160, lineHeight: 0.92, marginTop: 4, opacity: o(0.12), transform: `scale(${1 + (1 - e(0.12)) * 0.5})`}}>
        FREE ESTIMATE
      </div>
      <div style={{position: 'relative', display: 'inline-block', marginTop: 22, opacity: o(0.3), transform: `scale(${(0.6 + 0.4 * e(0.3)) * (1 - press * 0.07)})`}}>
        {ring > 0 && ring < 1 ? (
          <div style={{position: 'absolute', inset: -ring * 60, borderRadius: 999, border: `6px solid rgba(255,255,255,${0.8 * (1 - ring)})`}} />
        ) : null}
        <div
          style={{
            position: 'relative',
            overflow: 'hidden',
            borderRadius: 999,
            padding: '30px 46px',
            fontFamily: BODY,
            fontWeight: 900,
            fontSize: 49,
            lineHeight: 1,
            textShadow: 'none',
            background: `linear-gradient(#f2353c, ${RED} 55%, #b81218)`,
            border: '4px solid rgba(255,255,255,.9)',
            boxShadow: '0 14px 50px rgba(0,0,0,.6), 0 0 70px rgba(224,27,34,.65)',
          }}
        >
          CERTIFIEDCOLLISIONSA.COM
          {t > 17.2 && shine < 1 ? (
            <div style={{position: 'absolute', top: 0, bottom: 0, width: 130, left: `${shine * 130 - 20}%`, transform: 'skewX(-20deg)', background: 'linear-gradient(90deg,transparent,rgba(255,255,255,.55),transparent)'}} />
          ) : null}
        </div>
      </div>
      <div style={{fontFamily: BODY, fontWeight: 800, fontSize: 43, marginTop: 24, opacity: o(0.45)}}>7240 Bandera Rd · 210-879-4601</div>
    </div>
  );
};

export const SantaReindeer: React.FC = () => (
  <AbsoluteFill style={{background: '#000'}}>
    <OffthreadVideo src={f('graded.mp4')} muted />
    <Audio src={f('mix.wav')} />
    <Veil from={-1} to={20} side="top" h={420} a={0.45} />

    <Veil from={0.4} to={2} side="bottom" h={1000} />
    <Block top={1290}>
      <Line at={0.2} end={2} size={128} font="serif" mode="left">Even Santa</Line>
      <Line at={1.33} end={2} size={250} mode="slam">KNOWS</Line>
    </Block>

    <Veil from={2} to={4} side="top" h={900} />
    <Block top={400}>
      <Line at={2.12} end={4} size={122} font="serif" mode="rise">his most trusted</Line>
      <Line at={3.14} end={4} size={256} mode="slam">REINDEER</Line>
    </Block>

    <Veil from={4} to={7} side="bottom" h={900} a={0.6} />
    <Block top={1130}>
      <Line at={4.0} end={4.78} size={184} mode="left">ONLY GOES TO</Line>
      <Line at={4.8} end={5.38} size={264} mode="slam">ONE SHOP</Line>
      <Line at={5.4} end={6.95} size={128} font="serif" mode="right">on the</Line>
      <Line at={5.6} end={6.95} size={226} mode="slam">NORTHSIDE</Line>
    </Block>

    <Veil from={7} to={9} side="bottom" h={900} a={0.6} />
    <Block top={1130}>
      <Line at={6.98} end={9} size={112} font="serif" mode="rise">Certified Collision</Line>
      <Line at={8.22} end={9} size={268} mode="slam">BANDERA</Line>
    </Block>

    <Veil from={9} to={11} side="bottom" h={1000} a={0.7} />
    <Block top={1100}>
      <Line at={9.18} end={11} size={250} mode="slam">TOYOTA</Line>
      <Line at={9.76} end={11} size={250} mode="slam">CERTIFIED</Line>
    </Block>

    <Veil from={11} to={14} side="top" h={950} a={0.55} />
    <Block top={370}>
      <Line at={11} end={12} size={450} mode="slam">HO</Line>
      <Line at={12} end={13} size={450} mode="slam">HO</Line>
      <Line at={13} end={14} size={450} mode="slam">HO!</Line>
    </Block>

    <Veil from={16.3} to={20} side="bottom" h={1000} a={0.75} />
    <Block top={445}>
      <Line at={14.05} end={16.45} size={118} mode="rise">NOW THAT'S SOME</Line>
      <Line at={15.1} end={16.45} size={176} font="serif" mode="slam">holiday magic</Line>
    </Block>
    <Cta />
    <Logo />
  </AbsoluteFill>
);
