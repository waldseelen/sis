/**
 * ONERI - KANAL SAHIBI ONAYLAMADI. Yayinlanan hicbir videoda kullanilmaz.
 * PROPOSAL, NOT APPROVED by the channel owner: a calmer look for the US and UK quiz cards (CalmUS, CalmUK).
 * The approved look is PassTestLong. This file has its own root and is not part of src/Root.tsx:
 *   npx remotion still src/mock_calm.tsx CalmUS out/oneri_us.png --frame=1     (frame 0 question, frame 1 answer)
 */
import React from 'react';
import {AbsoluteFill, Composition, Img, registerRoot, staticFile, useCurrentFrame} from 'remotion';

type Option = {letter: string; text: string; sign?: string};

const US_OPTIONS: Option[] = [
	{letter: 'A', text: 'Keep right of the obstruction', sign: 'keep_right_obstruction'},
	{letter: 'B', text: 'No parking here', sign: 'no_parking_here'},
	{letter: 'C', text: 'No pedestrian crossing', sign: 'no_ped_crossing'},
];
const UK_OPTIONS: Option[] = [
	{letter: 'A', text: 'Cardiff'},
	{letter: 'B', text: 'London'},
	{letter: 'C', text: 'Edinburgh'},
	{letter: 'D', text: 'Belfast'},
];

const Car: React.FC<{color: string}> = ({color}) => (
	<svg width="72" height="44" viewBox="0 0 72 44" fill={color}>
		<path d="M14 18 L22 6 H50 L58 18 H64 Q70 18 70 24 V34 H2 V24 Q2 18 8 18 Z" />
		<circle cx="18" cy="35" r="7" />
		<circle cx="54" cy="35" r="7" />
	</svg>
);

const Row: React.FC<{o: Option; top: number; height: number; answered: boolean; right: boolean; uk: boolean}> = ({o, top, height, answered, right, uk}) => {
	const good = answered && right;
	const wrong = answered && !right;
	const card = uk ? '#F4F8FB' : '#1F2633';
	const text = uk ? '#14213D' : '#F2F4F7';
	const red = uk ? '#D4351C' : '#FF4D4F';
	const accent = uk ? '#FFB000' : '#FFCD00';
	return (
		<div style={{position: 'absolute', left: 96, top, width: 984, height, borderRadius: 16, boxSizing: 'border-box', display: 'flex',
			alignItems: 'center', padding: '0 28px', gap: 30, background: good ? '#1F7A45' : card,
			border: good ? '5px solid #3DDC84' : `2px solid ${uk ? '#F4F8FB' : '#5B6B88'}`}}>
			<div style={{width: 88, height: 88, borderRadius: 12, flexShrink: 0, display: 'flex', alignItems: 'center', justifyContent: 'center',
				fontSize: 50, fontWeight: 800, background: good ? '#FFFFFF' : wrong ? red : accent, color: good ? '#1F7A45' : wrong ? '#FFFFFF' : '#111'}}>
				{good ? '✓' : wrong ? '✗' : o.letter}
			</div>
			<div style={{flex: 1, fontSize: 50, fontWeight: 700, color: good ? '#FFFFFF' : wrong ? (uk ? '#4A5568' : '#C3CBD6') : text,
				textDecoration: wrong ? `line-through ${red} 6px` : 'none'}}>{o.text}</div>
			{wrong && o.sign ? <Img src={staticFile(`fhwa-signs/${o.sign}.png`)} style={{height: 120, width: 120, objectFit: 'contain'}} /> : null}
		</div>
	);
};

// frame 0 = question, frame 1 = answer shown
const CalmUS: React.FC = () => {
	const answered = useCurrentFrame() === 1;
	const lane = (x: number, color: string) => <div style={{position: 'absolute', left: x, top: 0, width: 6, height: 1080, background: color, opacity: 0.25}} />;
	return (
		<AbsoluteFill style={{background: '#0E1117', fontFamily: 'Arial, sans-serif', color: '#F2F4F7'}}>
			{lane(30, '#19D3E6')}
			{lane(48, '#FFCD00')}
			{lane(1866, '#FFCD00')}
			{lane(1884, '#19D3E6')}
			<div style={{position: 'absolute', left: 96, top: 54, fontSize: 36, fontWeight: 800, opacity: 0.6, letterSpacing: 2}}>PASS TEST · US</div>
			<div style={{position: 'absolute', right: 96, top: 54, fontSize: 40}}>Question 1 of 30</div>
			<div style={{position: 'absolute', left: 96, top: 170, fontSize: 64, fontWeight: 800, whiteSpace: 'nowrap'}}>What does this sign mean?</div>
			{US_OPTIONS.map((o, i) => <Row key={o.letter} o={o} top={300 + i * 184} height={160} answered={answered} right={o.letter === 'B'} uk={false} />)}
			<div style={{position: 'absolute', left: 1128, top: 170, width: 696, height: 620, borderRadius: 16, background: '#1F2633',
				border: '2px solid #5B6B88', boxSizing: 'border-box', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
				<Img src={staticFile('fhwa-signs/no_parking_here.png')} style={{width: 560, height: 560, objectFit: 'contain'}} />
			</div>
			<div style={{position: 'absolute', left: 1128, top: 826, width: 696, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14}}>
				<Car color="#FFCD00" />
				{answered ? <div style={{fontSize: 48, textAlign: 'center', lineHeight: 1.25, color: '#D5DCE6'}}>A red slash over the P means you may not park here.</div> : null}
			</div>
		</AbsoluteFill>
	);
};

const CalmUK: React.FC = () => {
	const answered = useCurrentFrame() === 1;
	return (
		<AbsoluteFill style={{background: '#0F1B33', fontFamily: 'Arial, sans-serif', color: '#F4F8FB'}}>
			<div style={{position: 'absolute', left: 96, top: 54, fontSize: 36, fontWeight: 800, opacity: 0.7, letterSpacing: 2}}>LIFE IN THE UK · PRACTICE</div>
			<div style={{position: 'absolute', right: 96, top: 54, fontSize: 40}}>Question 1 of 24</div>
			<div style={{position: 'absolute', left: 96, top: 170, fontSize: 64, fontWeight: 800}}>What is the capital city of the UK?</div>
			{UK_OPTIONS.map((o, i) => <Row key={o.letter} o={o} top={296 + i * 140} height={120} answered={answered} right={o.letter === 'B'} uk />)}
			<div style={{position: 'absolute', left: 1128, top: 296, width: 696, height: 540, borderRadius: 16, border: '4px solid #FFB000',
				boxSizing: 'border-box', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 300, fontWeight: 800, color: '#FFB000'}}>24</div>
			{answered ? (
				<div style={{position: 'absolute', left: 96, top: 888, width: 1728, fontSize: 46, lineHeight: 1.3, textAlign: 'center'}}>
					London is the capital of the UK. Cardiff, Edinburgh and Belfast are the capitals of Wales, Scotland and Northern Ireland.
				</div>
			) : null}
		</AbsoluteFill>
	);
};

registerRoot(() => (
	<>
		<Composition id="CalmUS" component={CalmUS} durationInFrames={2} fps={30} width={1920} height={1080} />
		<Composition id="CalmUK" component={CalmUK} durationInFrames={2} fps={30} width={1920} height={1080} />
	</>
));
