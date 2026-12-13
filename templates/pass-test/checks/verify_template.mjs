/**
 * Checks props files against the model the compositions draw with (src/questionModel.ts), frame by frame.
 *   node checks/verify_template.mjs <props.json> [more props files]
 * Exit code 1 and one line per problem when something fails. Plain Node 22.18+ or 24+ (type stripping), no packages.
 */
import {readFileSync} from 'node:fs';
import {FPS, LAYOUT, SAFE, layoutBoxes, sceneSeconds, sceneStateAt} from '../src/questionModel.ts';

const MAX_WAIT_SECONDS = 2; // MAX_WAIT_SECONDS in pt_common.py
const BANNED = /\bpick (a|one|your)\b|\ba, b,? or c\b|\bcount ?down\b|\bseconds? (left|to answer)\b/i;
const problems = new Set();
let frames = 0;
const fail = (where, what) => problems.add(`${where}: ${what}`);

const checkLayout = () => {
	for (const b of layoutBoxes()) {
		if (b.x < SAFE.left || b.x + b.w > SAFE.right || b.y < SAFE.top || b.y + b.h > SAFE.bottom) fail('layout', `${b.name} is outside the safe area`);
	}
	const py = readFileSync(new URL('../make_short.py', import.meta.url), 'utf8');
	const same = {
		OPTION_TOP: LAYOUT.optionTop(0), OPTION_H: LAYOUT.optionH, OPTION_GAP: LAYOUT.optionGap,
		BAR_X: LAYOUT.barTrack.x, BAR_Y: LAYOUT.barTrack.y, BAR_W: LAYOUT.barTrack.w,
		OPTION_X: LAYOUT.optionX, BADGE_INSET: LAYOUT.row.badgeX, BADGE_SIZE: LAYOUT.row.badgeSize,
	};
	for (const [name, want] of Object.entries(same)) {
		const got = Number(py.match(new RegExp(`^${name} = (\\d+)`, 'm'))?.[1]);
		if (got !== want) fail('layout', `${name} is ${got} in make_short.py but ${want} in questionModel.ts`);
	}
};

const checkQuestion = (where, q, seconds) => {
	const tl = q.timeline;
	for (const key of ['countdownStart', 'countdownEnd', 'countOnsets', 'pickWords']) {
		if (key in tl) fail(where, `old field ${key}: build these props again`);
	}
	if (tl.optionsEnd !== undefined && tl.explainStart - tl.optionsEnd > MAX_WAIT_SECONDS) fail(where, 'silent wait before the first elimination');
	const wrong = q.options.filter((o) => o.letter !== q.correct).map((o) => o.letter);
	const struckOrder = [];
	let revealedAt = null;
	for (let f = 0; f < Math.ceil(seconds * FPS); f++, frames++) {
		const t = f / FPS;
		const s = sceneStateAt(q, t);
		for (const o of s.options) {
			if (o.struck && o.correct) fail(where, 'the correct option is struck through');
			if (o.revealed && !o.correct) fail(where, `wrong option ${o.letter} is shown as correct`);
			if (o.struck && !struckOrder.includes(o.letter)) struckOrder.push(o.letter);
			if (o.revealed && revealedAt === null) {
				revealedAt = t;
				if (struckOrder.length !== wrong.length) fail(where, 'the correct answer is shown before every wrong option is eliminated');
			}
		}
		if (!['none', 'explain', 'answer', 'closing'].includes(s.band.mode)) fail(where, `unexpected band ${s.band.mode}`);
		const band = [...(s.band.words ?? []), ...(s.band.answer ?? []), ...(s.band.explain ?? [])].map((w) => w.text).join(' ');
		if (BANNED.test([s.hook, band, ...(s.hookWords ?? []).map((w) => w.text)].join(' '))) fail(where, 'banned phrase on screen');
	}
	if (struckOrder.join() !== wrong.join()) fail(where, `eliminated ${struckOrder.join() || 'nothing'}, expected ${wrong.join()}`);
	if (revealedAt === null) fail(where, 'the correct answer is never shown');
};

const files = process.argv.slice(2);
if (files.length === 0) {
	console.error('usage: node checks/verify_template.mjs <props.json> [...]');
	process.exit(2);
}
checkLayout();
for (const file of files) {
	const props = JSON.parse(readFileSync(file, 'utf8'));
	if (props.blocks) {
		if (BANNED.test([props.title, props.intro?.hook, props.outroTitle, props.outroSubtitle].join(' | '))) fail(file, 'banned phrase in the intro or outro');
		let end = 0;
		for (const b of props.blocks) {
			if (b.start < end) fail(`Q${b.questionNo}`, 'overlaps the question before it');
			end = b.start + b.duration;
			checkQuestion(`Q${b.questionNo}`, b.data, b.duration);
		}
		if (props.introSeconds + end > props.totalSeconds - props.outroSeconds + 0.01) fail(file, 'the last question runs into the outro');
	} else {
		checkQuestion(`Q${props.questionNo}`, props, sceneSeconds(props));
	}
}
for (const p of problems) console.log('FAIL', p);
console.log(`${problems.size === 0 ? 'PASS' : 'FAIL'} sablon kontrolu: ${files.length} dosya, ${frames} kare, ${problems.size} sorun`);
process.exit(problems.size === 0 ? 0 : 1);
