/**
 * Pure, render-independent model of one PASS TEST question. PassTestQuestion.tsx (Short), PassTestLong.tsx and
 * checks/verify_template.mjs all read these functions, so what the check tests is what the composition draws.
 *
 * Order of a question (owner rule): question and options, wrong options eliminated one by one, correct answer last.
 * There is no "Pick A, B or C" line and no countdown.
 *
 * Type-only syntax on purpose (no enums, no parameter properties): the check imports this file directly with Node's
 * type stripping.
 */

export const FPS = 30;
export const WIDTH = 1080;
export const HEIGHT = 1920;
/** Hold the last frame this long after the narration ends. */
export const TAIL_SECONDS = 1.0;
export const STRIKE_SECONDS = 0.4;
export const REVEAL_SECONDS = 0.35;
/** Progress bar fills over this long after the spoken "Question" (timeline.counterAt). */
export const BAR_FILL_SECONDS = 0.5;

/**
 * Platform UI zones. Essential content stays inside x 60..920 (right 160 px is the action column)
 * and y 220..1700 (bottom 220 px is the caption and title bar on Shorts).
 */
export const SAFE = {left: 60, right: 920, top: 220, bottom: 1700};

/** Font sizes in px. */
export const FONT_PX = {
	brand: 40,
	counter: 44,
	label: 48,
	hook: 56,
	option: 46,
	answer: 52,
	answerExplain: 44,
	explain: 46,
};

export const COLORS = {
	navyDeep: '#050D1C',
	navyTop: '#0A1A33',
	row: '#10284D',
	edge: '#3DA9FF',
	yellow: '#FFC72C',
	white: '#FFFFFF',
	red: '#FF4D4D',
	green: '#1E9E5A',
};

export type Letter = 'A' | 'B' | 'C';
export type SignId =
	| 'slippery'
	| 'deer'
	| 'narrow_bridge'
	| 'y_intersection'
	| 'bump'
	| 'trucks_crossing'
	| 'do_not_enter'
	| 'weight_limit_10t'
	| 'no_trucks'
	| 'slower_keep_right'
	| 'pass_with_care'
	| 'no_turn_on_red'
	| 'lane_turn_left'
	| 'stop_here_on_red'
	| 'no_turns'
	| 'merge'
	| 'pavement_ends'
	| 'right_turn_ahead'
	| 'right_lane_ends'
	| 'low_shoulder'
	| 'one_lane_bridge'
	| 'exit_speed_25'
	| 'no_outlet'
	| 'added_lane'
	| 'no_ped_crossing'
	| 'advisory_35'
	| 'divided_highway'
	| 't_intersection'
	| 'yield'
	| 'stop'
	| 'dead_end'
	| 'traffic_signal'
	| 'school_zone'
	| 'wrong_way'
	| 'road_closed'
	| 'emergency_vehicle'
	| 'railroad'
	| 'hill'
	| 'do_not_pass'
	| 'one_way'
	| 'no_right_turn'
	| 'cross_road'
	| 'no_parking'
	| 'no_left_turn'
	| 'divided_highway_ends'
	| 'keep_right_obstruction'
	| 'no_parking_here'
	| 'horses'
	| 'lane_ends_merge_left'
	| 'lane_ends_left'
	| 'detour'
	| 'winding_road'
	| 'bicycle_crossing'
	| 'pedestrian_crossing'
	| 'dip'
	| 'uneven_lanes'
	| 'stop_ahead'
	| 'yield_ahead';
export type Option = {letter: Letter; text: string; sign?: SignId};
export type Strike = {letter: Letter; at: number};
/** One displayed word of a text block and the whisper-measured onset of its first spoken token. */
export type WordAt = {text: string; at: number};
/** A displayed word together with whether it is on screen yet (hidden words keep their layout space). */
export type Revealed = {text: string; shown: boolean};

export type Timeline = {
	/**
	 * Whisper-measured time of the spoken "Question". The counter, header and progress bar appear
	 * here. Optional: without it everything is on screen from frame 0.
	 */
	counterAt?: number;
	/**
	 * Whisper-measured onset of the letter of each answer (A, B, C order). Each answer row appears
	 * at its own onset. Optional: without it the rows appear at counterAt.
	 */
	optionAt?: number[];
	/** Per answer, the words of its text, each at its own onset (same order as options). */
	optionWords?: WordAt[][];
	/** End of the last spoken option. The first elimination follows after a short breath, not a countdown. */
	optionsEnd?: number;
	explainStart: number;
	explainEnd: number;
	/** Wrong answers get a red strike at these times (whisper-measured onset of "Not A.", "Not C."). */
	strikes: Strike[];
	explainText: string;
	/** Whisper-measured onset of the spoken answer letter. */
	answerAt: number;
	answerText: string;
	answerExplain: string;
	/** Whisper-measured onset of the closing line; shown on screen from here. */
	closingAt?: number;
	closingText?: string;
	/**
	 * Per-word onsets. Each word of the block is drawn at its own spoken onset. Optional: without
	 * them the whole block shows at once.
	 */
	explainWords?: WordAt[];
	/** Whisper-measured onset of the first word of the answer line ("The answer is ..."). */
	answerStartAt?: number;
	answerWords?: WordAt[];
	answerExplainWords?: WordAt[];
	closingWords?: WordAt[];
	/** The headline "What does this sign mean?", word by word, after the spoken "Question". */
	headlineWords?: WordAt[];
	/** The spoken hook (QuestionData.hookText), word by word, before "Question". */
	hookWords?: WordAt[];
	endAt: number;
};

export type QuestionData = {
	questionNo: number;
	total: number;
	/** Headline after the spoken "Question": "What does this sign mean?" */
	hook: string;
	/** The spoken and written hook before Question 1 (Shorts). */
	hookText?: string;
	sign: SignId;
	options: Option[];
	correct: Letter;
	timeline: Timeline;
	/** Narration file in public/ (voice/<name>.wav). Played by the composition. */
	audioSrc?: string;
	/** Provenance, for the record. Not used for rendering. */
	source?: Record<string, unknown>;
};

export type Box = {name: string; x: number; y: number; w: number; h: number};

const OPTION_TOP = 926;
const OPTION_H = 144;
const OPTION_GAP = 14;

/** Every box the Short draws, in 1080x1920 px. The check tests these against SAFE. */
export const LAYOUT = {
	brand: {x: 60, y: 236, w: 420, h: 56},
	counter: {x: 700, y: 236, w: 220, h: 56},
	barTrack: {x: 60, y: 314, w: 860, h: 16},
	/** Hook before Question 1; headline "QUESTION NN" label and the headline after it. */
	hook: {x: 60, y: 346, w: 860, h: 150},
	sign: {x: 60, y: 512, w: 860, h: 400},
	signArt: 340,
	optionX: 60,
	optionW: 860,
	optionH: OPTION_H,
	optionGap: OPTION_GAP,
	optionTop: (i: number): number => OPTION_TOP + i * (OPTION_H + OPTION_GAP),
	/** Inside each answer row: letter badge, small sign, text start and right padding (px). */
	row: {badgeX: 18, badgeSize: 92, signX: 124, signSize: 96, textX: 236, textRightPad: 24},
	band: {x: 60, y: 1400, w: 860, h: 300},
};

export const layoutBoxes = (): Box[] => {
	const boxes: Box[] = [
		{name: 'brand', ...LAYOUT.brand},
		{name: 'counter', ...LAYOUT.counter},
		{name: 'barTrack', ...LAYOUT.barTrack},
		{name: 'hook', ...LAYOUT.hook},
		{name: 'sign', ...LAYOUT.sign},
	];
	for (let i = 0; i < 3; i++) {
		boxes.push({name: `option${i}`, x: LAYOUT.optionX, y: LAYOUT.optionTop(i), w: LAYOUT.optionW, h: OPTION_H});
	}
	boxes.push({name: 'band', ...LAYOUT.band});
	return boxes;
};

export const pad2 = (n: number): string => String(n).padStart(2, '0');

/** Fraction of the progress track that is filled: n / total. Static, never animated. */
export const barFraction = (q: QuestionData): number => q.questionNo / q.total;

export type OptionView = {
	letter: Letter;
	text: string;
	sign?: SignId;
	/** False until this answer's own letter is spoken. */
	visible: boolean;
	/** The answer's words; each is shown at its own onset, or the whole text at once without word times. */
	words: Revealed[];
	struck: boolean;
	correct: boolean;
	revealed: boolean;
};

export type Band =
	| {mode: 'none'}
	| {mode: 'explain'; words: Revealed[]}
	| {mode: 'answer'; answer: Revealed[]; explain: Revealed[]}
	| {mode: 'closing'; words: Revealed[]};

/**
 * Words of one text block with their reveal state at time t. Without per-word onsets the whole
 * block is shown (older data).
 */
export const revealWords = (words: WordAt[] | undefined, text: string, t: number): Revealed[] => {
	if (!words || words.length === 0) return [{text, shown: true}];
	return words.map((w) => ({text: w.text, shown: t >= w.at - 1e-9}));
};

export type SceneState = {
	/** False before the spoken "Question": counter, header and answers are hidden. */
	started: boolean;
	header: string;
	counter: string;
	barFraction: number;
	/** Hook words before Question 1 (null when the data has no hookText, or after "Question"). */
	hookWords: Revealed[] | null;
	/** Headline words after "Question" (without word times: the whole headline at once). */
	headlineWords: Revealed[];
	hook: string;
	sign: SignId;
	options: OptionView[];
	band: Band;
};

/** What is on screen at time t (seconds from the start of this question's scene). */
export const sceneStateAt = (q: QuestionData, t: number): SceneState => {
	const tl = q.timeline;
	const started = tl.counterAt === undefined || t >= tl.counterAt;
	const revealed = t >= tl.answerAt;
	const optionAt = (i: number): number => tl.optionAt?.[i] ?? tl.counterAt ?? 0;
	const allOptionsAt = Math.max(optionAt(0), optionAt(1), optionAt(2));
	const options: OptionView[] = q.options.map((o, i) => {
		const visible = started && t >= optionAt(i);
		return {
			letter: o.letter,
			text: o.text,
			sign: o.sign,
			visible,
			words: revealWords(tl.optionWords?.[i], o.text, t),
			struck: visible && o.letter !== q.correct && tl.strikes.some((s) => s.letter === o.letter && t >= s.at),
			correct: o.letter === q.correct,
			revealed: visible && o.letter === q.correct && revealed,
		};
	});

	// The answer band opens at the first word of the answer line (before the letter is revealed),
	// so "The answer is" is on screen when it is spoken. Falls back to answerAt for older data.
	const answerStart = tl.answerStartAt ?? tl.answerAt;
	let band: Band;
	if (!started || t < allOptionsAt) {
		band = {mode: 'none'};
	} else if (tl.closingAt !== undefined && tl.closingText && t >= tl.closingAt) {
		band = {mode: 'closing', words: revealWords(tl.closingWords, tl.closingText, t)};
	} else if (t >= answerStart) {
		band = {
			mode: 'answer',
			answer: revealWords(tl.answerWords, tl.answerText, t),
			explain: revealWords(tl.answerExplainWords, tl.answerExplain, t),
		};
	} else if (t >= tl.explainStart) {
		band = {mode: 'explain', words: revealWords(tl.explainWords, tl.explainText, t)};
	} else {
		band = {mode: 'none'};
	}

	const fill =
		tl.counterAt === undefined
			? barFraction(q)
			: barFraction(q) * clamp01((t - tl.counterAt) / BAR_FILL_SECONDS);

	return {
		started,
		header: started ? `QUESTION ${pad2(q.questionNo)}` : '',
		counter: started ? `${q.questionNo}/${q.total}` : '',
		barFraction: fill,
		hookWords: q.hookText && !started ? revealWords(tl.hookWords, q.hookText, t) : null,
		headlineWords: started ? revealWords(tl.headlineWords, q.hook, t) : [],
		hook: q.hook,
		sign: q.sign,
		options,
		band,
	};
};

const clamp01 = (v: number): number => Math.min(1, Math.max(0, v));

/** Scene length in seconds: narration end plus a short hold. */
export const sceneSeconds = (q: QuestionData): number => q.timeline.endAt + TAIL_SECONDS;
