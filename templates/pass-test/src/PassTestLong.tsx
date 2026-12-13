import React from 'react';
import {AbsoluteFill, Audio, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

import {COLORS, QuestionData, sceneStateAt, SignId} from './questionModel';
import {SignArt} from './signs';

/**
 * Long-form 16:9 composition (1920x1080). Each question keeps its own measured timeline, from the
 * same per-question timing model as the Shorts (`sceneStateAt`). The builder places the questions one
 * after another in one audio track and writes the offsets to the props file (build_long.py).
 */

export type LongBlock = {
	questionNo: number;
	/** Seconds from the start of the video where this question's scene begins. */
	start: number;
	/** Seconds the scene lasts (narration end plus a short hold). */
	duration: number;
	/** Hardest first: 3 is the hardest. Used by the build's check only. */
	difficulty?: number;
	data: QuestionData;
};

export type WordTime = {text: string; at: number};

export type LongProps = {
	title: string;
	introSeconds: number;
	outroSeconds: number;
	totalSeconds: number;
	blocks: LongBlock[];
	/** Track in public/; empty in the sample data, which has no sound. */
	audioSrc: string;
	/** The spoken and written hook of the intro, word by word (seconds from the video start). */
	intro?: {hook: string; words: WordTime[]};
	outroTitle?: string;
	outroSubtitle?: string;
	/** Small brand mark drawn on every frame. */
	watermark?: string;
};

const FONT = 'Arial, Helvetica, sans-serif';
const HEAVY = '"Arial Black", Arial, sans-serif';

const position = (left: number, top: number, width: number, height: number): React.CSSProperties => ({
	position: 'absolute', left, top, width, height,
});

const QuestionScene: React.FC<{block: LongBlock}> = ({block}) => {
	const frame = useCurrentFrame();
	const {fps, width, height} = useVideoConfig();
	const q = block.data;
	const t = Math.min(frame / fps, (q.timeline.closingAt ?? Infinity) - 0.01);
	const state = sceneStateAt(q, t);
	const band = state.band;
	const explanation = band.mode === 'explain' ? band.words : [];
	return (
		<AbsoluteFill style={{background: COLORS.navyDeep, color: COLORS.white, fontFamily: FONT}}>
			<div style={{...position(0, 0, 1672, 941), transformOrigin: 'top left',
				transform: `scale(${width / 1672}, ${height / 941})`}}>
				<Img src={staticFile('pass-test-approved-neon.png')} style={position(0, 0, 1672, 941)} />
				<div style={{...position(697, 27, 190, 55), display: 'grid', placeItems: 'center', fontFamily: HEAVY, fontSize: 34}}>
					{state.started ? state.counter : null}
				</div>
				<div style={{...position(931, 43, 529, 29), backgroundColor: '#073753', borderRadius: 15, overflow: 'hidden'}}>
					{/* Progress through the test (question n of total). It is not a timer. */}
					<div style={{width: `${Math.max(state.barFraction, (q.questionNo - 1) / q.total) * 100}%`, height: '100%', borderRadius: 15, backgroundColor: '#ffe400'}} />
				</div>
				<div style={{...position(68, 168, 940, 168), display: 'flex', flexDirection: 'column',
					justifyContent: 'center', gap: 16, fontFamily: HEAVY}}>
					{state.started && <div style={{fontSize: 30, letterSpacing: 2, color: '#ffe400'}}>{state.header}</div>}
					<div style={{fontSize: 56, lineHeight: 1.1, overflowWrap: 'anywhere'}}>{state.hook}</div>
				</div>
				<div style={{...position(1099, 204, 526, 494), display: 'grid', placeItems: 'center'}}>
					<SignArt sign={state.sign} size={374} />
				</div>
				{state.options.map((option, i) => {
					if (!option.visible) return null;
					const top = [408, 527, 646][i];
					const displaySign = option.struck || option.revealed;
					return (
						<React.Fragment key={option.letter}>
							{option.struck && <div style={{...position(57, top + 5, 108, 84), borderRadius: 24,
								background: '#b51f26', display: 'grid', placeItems: 'center', fontFamily: HEAVY,
								fontStyle: 'italic', fontSize: 59}}>{option.letter})</div>}
							<div style={{...position(181, top + 8, option.revealed ? 650 : 716, 81), display: 'flex', alignItems: 'center',
								fontSize: 43, fontWeight: 800, lineHeight: 1.04, overflowWrap: 'anywhere',
								color: option.revealed ? '#52f19a' : COLORS.white,
								textDecoration: option.struck ? 'line-through' : 'none',
								textDecorationColor: '#ff413f', textDecorationThickness: 5}}>
								<span>{option.words.map((word, index) => (
									<React.Fragment key={index}><span style={{visibility: word.shown ? 'visible' : 'hidden'}}>{word.text}</span>{' '}</React.Fragment>
								))}</span>
							</div>
							{displaySign && option.sign && <div style={{...position(903, top, 112, 96), display: 'grid', alignItems: 'center', justifyItems: 'center'}}>
								<SignArt sign={option.sign} size={option.revealed ? 90 : option.sign === 'one_way' ? 110 : 106} />
							</div>}
							{option.revealed && <span style={{...position(850, top + 17, 37, 60), color: '#52f19a', fontSize: 45}}>✓</span>}
						</React.Fragment>
					);
				})}
				<div style={{...position(220, 802, 1378, 92), display: 'flex', alignItems: 'center',
					justifyContent: 'center', textAlign: 'center', fontSize: 44, fontWeight: 800, lineHeight: 1.04}}>
					{explanation.filter((word) => word.shown).map((word) => word.text).join(' ')}
				</div>
			</div>
		</AbsoluteFill>
	);
};

const TitleCard: React.FC<{title: string; subtitle?: string; words?: WordTime[]}> = ({title, subtitle, words}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const t = frame / fps;
	return (
		<AbsoluteFill style={{background: COLORS.navyDeep, color: COLORS.white, fontFamily: FONT, alignItems: 'center', justifyContent: 'center', textAlign: 'center'}}>
			<div style={{fontFamily: HEAVY, fontSize: 96, lineHeight: 1.05, maxWidth: 1600}}>{title}</div>
			{words && words.length > 0 ? (
				<div style={{marginTop: 48, width: 1500, fontFamily: HEAVY, fontSize: 46, lineHeight: 1.25, color: COLORS.yellow, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: 12}}>
					{words.map((w, i) => (
						<span key={i} style={{opacity: t >= w.at - 1e-9 ? 1 : 0}}>{w.text}</span>
					))}
				</div>
			) : null}
			{subtitle ? <div style={{marginTop: 40, fontSize: 48, color: COLORS.yellow, maxWidth: 1400}}>{subtitle}</div> : null}
		</AbsoluteFill>
	);
};

const IntroHook: React.FC<{title: string; words: WordTime[]; sign: SignId}> = ({title, words, sign}) => {
	const frame = useCurrentFrame();
	const {fps, width, height} = useVideoConfig();
	return (
		<AbsoluteFill style={{background: COLORS.navyDeep, color: COLORS.white, fontFamily: HEAVY}}>
			<div style={{...position(0, 0, 1672, 941), transformOrigin: 'top left',
				transform: `scale(${width / 1672}, ${height / 941})`}}>
				<Img src={staticFile('pass-test-approved-neon.png')} style={position(0, 0, 1672, 941)} />
				<div style={{...position(68, 176, 940, 156), display: 'grid', alignItems: 'center',
					fontSize: 47, lineHeight: 1.12}}>{title.replace(/,?\s+hardest first$/i, '')}</div>
				<div style={{...position(1099, 204, 526, 494), display: 'grid', placeItems: 'center'}}>
					<SignArt sign={sign} size={374} />
				</div>
				<div style={{...position(47, 405, 985, 342), boxSizing: 'border-box', padding: '28px 44px',
					background: '#011834', borderRadius: 32, border: '4px solid #b8faff',
					boxShadow: '0 0 8px 3px #00d8ff, inset 0 0 7px #00d8ff', color: '#ffe400', fontSize: 52,
					lineHeight: 1.23, textAlign: 'center', display: 'grid', alignItems: 'center'}}>
					<div>{words.map((word, i) => (
						<React.Fragment key={i}>
							<span style={{visibility: frame / fps >= word.at - 1e-9 ? 'visible' : 'hidden'}}>{word.text}</span>{' '}
						</React.Fragment>
					))}</div>
				</div>
			</div>
		</AbsoluteFill>
	);
};

export const PassTestLong: React.FC<LongProps> = (props) => {
	const {fps} = useVideoConfig();
	const time = useCurrentFrame() / fps;
	const outroStart = props.totalSeconds - props.outroSeconds;
	return (
		<AbsoluteFill style={{backgroundColor: COLORS.navyDeep}}>
			<Sequence from={0} durationInFrames={Math.round(props.introSeconds * fps)}>
				{props.intro?.words.length && props.blocks[0]
					? <IntroHook title={props.title} words={props.intro.words} sign={props.blocks[0].data.sign} />
					: <TitleCard title={props.title} />}
			</Sequence>
			{props.blocks.map((b) => (
				<Sequence key={b.questionNo + '-' + b.start} from={Math.round((props.introSeconds + b.start) * fps)} durationInFrames={Math.round(b.duration * fps)}>
					<QuestionScene block={b} />
				</Sequence>
			))}
			<Sequence from={Math.round(outroStart * fps)} durationInFrames={Math.round(props.outroSeconds * fps)}>
				<TitleCard
					title={props.outroTitle ?? `You finished ${props.blocks.length} road signs`}
					subtitle={props.outroSubtitle ?? 'Subscribe for the next road sign test.'}
				/>
			</Sequence>
			{props.audioSrc ? <Audio src={staticFile(props.audioSrc)} /> : null}
			{props.watermark && (time >= outroStart || (time < props.introSeconds && !props.intro?.words.length)) ? (
				<div style={{position: 'absolute', right: 60, bottom: 30, fontFamily: HEAVY, fontSize: 30, letterSpacing: 2, color: COLORS.white, opacity: 0.35}}>{props.watermark}</div>
			) : null}
		</AbsoluteFill>
	);
};
