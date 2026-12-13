import React from 'react';
import {Audio, AbsoluteFill, CalculateMetadataFunction, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {
	COLORS,
	FONT_PX,
	FPS,
	LAYOUT,
	QuestionData,
	REVEAL_SECONDS,
	Revealed,
	STRIKE_SECONDS,
	sceneSeconds,
	sceneStateAt,
} from './questionModel';
import {SignArt} from './signs';

/**
 * PassTestQuestion: one question per composition, all content from props.
 *
 * Template rules:
 * - Every visible element is computed from `t` and the question's own data. No clip, no baked-in UI.
 * - Before "Question": the spoken hook is written on screen, word by word, at its spoken onsets.
 * - After "Question": "QUESTION NN" and the headline appear, word by word; the counter and bar follow.
 * - Each answer row appears at its spoken letter; its words appear at their own onsets.
 * - Explanation, answer and closing are word by word. No "Pick A, B or C" prompt, no countdown.
 * - Layout boxes are in LAYOUT (questionModel.ts) and are inside the safe area (verify_template.mjs).
 * - props.audioSrc is the mixed, loudness-normalized narration; it plays from t = 0.
 */

const clamp01 = (v: number): number => Math.min(1, Math.max(0, v));

const Background: React.FC = () => (
	<AbsoluteFill
		style={{
			backgroundColor: COLORS.navyDeep,
			background: `linear-gradient(180deg, ${COLORS.navyTop} 0%, ${COLORS.navyDeep} 45%, #07142A 100%)`,
		}}
	/>
);

/**
 * A text block drawn word by word. A word that is not spoken yet is transparent, not removed, so the
 * line breaks do not move while the words appear.
 */
const WordsText: React.FC<{words: Revealed[]}> = ({words}) => (
	<>
		{words.map((w, i) => (
			<React.Fragment key={i}>
				<span style={{opacity: w.shown ? 1 : 0}}>{w.text}</span>
				{i < words.length - 1 ? ' ' : null}
			</React.Fragment>
		))}
	</>
);

export const PassTestQuestion: React.FC<QuestionData> = (q) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const t = frame / fps;
	const s = sceneStateAt(q, t);
	const tl = q.timeline;

	const heavy = '"Arial Black", "Segoe UI Black", Arial, Helvetica, sans-serif';
	const body = 'Arial, "Segoe UI", Helvetica, sans-serif';
	const row = LAYOUT.row;

	return (
		<AbsoluteFill style={{fontFamily: body}}>
			<Background />
			{/* Narration (edge-tts, mixed and loudness-normalized by make_short.py). */}
			{q.audioSrc ? <Audio src={staticFile(q.audioSrc)} /> : null}

			{/* Brand, top-left */}
			<div
				style={{
					position: 'absolute',
					left: LAYOUT.brand.x,
					top: LAYOUT.brand.y,
					width: LAYOUT.brand.w,
					height: LAYOUT.brand.h,
					display: 'flex',
					alignItems: 'center',
					color: COLORS.white,
					fontFamily: heavy,
					fontSize: FONT_PX.brand,
					letterSpacing: 4,
				}}
			>
				PASS TEST
			</div>

			{/* Counter, top-right: n/total. Appears at the spoken "Question". */}
			{s.counter !== '' && (
				<div
					style={{
						position: 'absolute',
						left: LAYOUT.counter.x,
						top: LAYOUT.counter.y,
						width: LAYOUT.counter.w,
						height: LAYOUT.counter.h,
						display: 'flex',
						alignItems: 'center',
						justifyContent: 'center',
						borderRadius: 28,
						border: `3px solid ${COLORS.edge}`,
						backgroundColor: COLORS.row,
						color: COLORS.white,
						fontFamily: heavy,
						fontSize: FONT_PX.counter,
						boxSizing: 'border-box',
					}}
				>
					{s.counter}
				</div>
			)}

			{/* Progress track: fill width = n / total, filled over BAR_FILL_SECONDS after counterAt */}
			<div
				style={{
					position: 'absolute',
					left: LAYOUT.barTrack.x,
					top: LAYOUT.barTrack.y,
					width: LAYOUT.barTrack.w,
					height: LAYOUT.barTrack.h,
					borderRadius: 8,
					backgroundColor: COLORS.row,
					overflow: 'hidden',
				}}
			>
				<div
					style={{
						width: `${s.barFraction * 100}%`,
						height: '100%',
						backgroundColor: COLORS.yellow,
						borderRadius: 8,
					}}
				/>
			</div>

			{/* Hook box: before "Question" the spoken hook; after it the label and the headline. */}
			<div
				style={{
					position: 'absolute',
					left: LAYOUT.hook.x,
					top: LAYOUT.hook.y,
					width: LAYOUT.hook.w,
					height: LAYOUT.hook.h,
					display: 'flex',
					flexDirection: 'column',
					alignItems: 'center',
					justifyContent: s.started ? 'flex-start' : 'center',
					textAlign: 'center',
					color: COLORS.white,
					fontFamily: heavy,
					textShadow: '0 6px 22px rgba(0,0,0,0.6)',
				}}
			>
				{s.started ? (
					<>
						<div
							style={{
								color: COLORS.yellow,
								fontSize: FONT_PX.label,
								letterSpacing: 3,
								lineHeight: '52px',
								height: 52,
							}}
						>
							{s.header}
						</div>
						<div style={{fontSize: FONT_PX.hook, lineHeight: 1.1, marginTop: 6}}>
							<WordsText words={s.headlineWords} />
						</div>
					</>
				) : s.hookWords ? (
					<div style={{fontSize: FONT_PX.hook, lineHeight: 1.1}}>
						<WordsText words={s.hookWords} />
					</div>
				) : null}
			</div>

			{/* Sign card: the sign of this question only. */}
			<div
				style={{
					position: 'absolute',
					left: LAYOUT.sign.x,
					top: LAYOUT.sign.y,
					width: LAYOUT.sign.w,
					height: LAYOUT.sign.h,
					borderRadius: 36,
					backgroundColor: COLORS.row,
					border: `5px solid ${COLORS.edge}`,
					boxSizing: 'border-box',
					display: 'flex',
					alignItems: 'center',
					justifyContent: 'center',
				}}
			>
				<SignArt sign={s.sign} size={LAYOUT.signArt} />
			</div>

			{/* Answers: each row appears at its spoken letter; its words appear at their own onsets. */}
			{s.options.map((o, i) => {
				if (!o.visible) return null;
				const top = LAYOUT.optionTop(i);
				const strike = o.struck
					? clamp01((t - (tl.strikes.find((k) => k.letter === o.letter)?.at ?? t)) / STRIKE_SECONDS)
					: 0;
				const revealOpacity = o.correct ? clamp01((t - tl.answerAt) / REVEAL_SECONDS) : 0;
				return (
					<div
						key={o.letter}
						style={{
							position: 'absolute',
							left: LAYOUT.optionX,
							top,
							width: LAYOUT.optionW,
							height: LAYOUT.optionH,
							borderRadius: 26,
							backgroundColor: COLORS.row,
							border: `4px solid ${COLORS.edge}`,
							boxSizing: 'border-box',
						}}
					>
						{/* Green overlay for the correct answer, fades in at the reveal */}
						<div
							style={{
								position: 'absolute',
								inset: 0,
								borderRadius: 22,
								backgroundColor: COLORS.green,
								border: `4px solid ${COLORS.white}`,
								boxSizing: 'border-box',
								opacity: revealOpacity,
							}}
						/>
						{/* Letter badge */}
						<div
							style={{
								position: 'absolute',
								left: row.badgeX,
								top: (LAYOUT.optionH - row.badgeSize) / 2,
								width: row.badgeSize,
								height: row.badgeSize,
								borderRadius: row.badgeSize / 2,
								backgroundColor: o.correct && o.revealed ? COLORS.white : COLORS.yellow,
								color: o.correct && o.revealed ? COLORS.green : COLORS.navyDeep,
								fontFamily: heavy,
								fontSize: 56,
								display: 'flex',
								alignItems: 'center',
								justifyContent: 'center',
							}}
						>
							{o.letter}
						</div>
						{/* Small real sign for this option (same drawing family as the big sign) */}
						{(o.struck || o.revealed) && o.sign && (
							<div
								style={{
									position: 'absolute',
									left: row.signX,
									top: (LAYOUT.optionH - row.signSize) / 2,
									width: row.signSize,
									height: row.signSize,
									opacity: o.struck ? 0.55 : 1,
								}}
							>
								<SignArt sign={o.sign} size={row.signSize} />
							</div>
						)}
						{/* Answer text. The strike sits on a wrapper exactly as wide as the text, so it stops at the last letter. */}
						<div
							style={{
								position: 'absolute',
								left: row.textX,
								right: row.textRightPad,
								top: 0,
								height: LAYOUT.optionH,
								display: 'flex',
								alignItems: 'center',
								color: COLORS.white,
								fontFamily: body,
								fontWeight: 700,
								fontSize: FONT_PX.option,
								lineHeight: 1.1,
							}}
						>
							<span style={{position: 'relative', display: 'inline-block', whiteSpace: 'nowrap'}}>
								<span style={{opacity: o.struck ? 0.55 : 1}}>
									<WordsText words={o.words} />
								</span>
								{/* Red strike for wrong answers, drawn across the text */}
								{o.struck && (
									<span
										style={{
											position: 'absolute',
											left: 0,
											top: '50%',
											transform: 'translateY(-50%)',
											width: `${strike * 100}%`,
											height: 10,
											borderRadius: 5,
											backgroundColor: COLORS.red,
										}}
									/>
								)}
							</span>
						</div>
					</div>
				);
			})}

			{/* Explanation band: explanation -> answer -> closing, one at a time; hidden while the options are read */}
			<div
				style={{
					position: 'absolute',
					left: LAYOUT.band.x,
					top: LAYOUT.band.y,
					width: LAYOUT.band.w,
					height: LAYOUT.band.h,
					borderRadius: 26,
					backgroundColor: COLORS.row,
					border: `4px solid ${COLORS.yellow}`,
					boxSizing: 'border-box',
					display: 'flex',
					alignItems: 'center',
					justifyContent: 'center',
					padding: 24,
					opacity: s.band.mode === 'none' ? 0 : 1,
				}}
			>
				{s.band.mode === 'explain' && (
					<div
						style={{
							color: COLORS.white,
							fontSize: FONT_PX.explain,
							fontWeight: 700,
							lineHeight: 1.25,
							textAlign: 'center',
						}}
					>
						<WordsText words={s.band.words} />
					</div>
				)}
				{s.band.mode === 'answer' && (
					<div style={{textAlign: 'center'}}>
						<div
							style={{
								color: COLORS.yellow,
								fontFamily: heavy,
								fontSize: FONT_PX.answer,
								lineHeight: 1.12,
								textWrap: 'balance',
								marginBottom: 16,
							}}
						>
							<WordsText words={s.band.answer} />
						</div>
						<div
							style={{
								color: COLORS.white,
								fontSize: FONT_PX.answerExplain,
								fontWeight: 700,
								lineHeight: 1.25,
							}}
						>
							<WordsText words={s.band.explain} />
						</div>
					</div>
				)}
				{s.band.mode === 'closing' && (
					<div
						style={{
							color: COLORS.white,
							fontSize: FONT_PX.explain,
							fontWeight: 700,
							lineHeight: 1.25,
							textAlign: 'center',
						}}
					>
						<WordsText words={s.band.words} />
					</div>
				)}
			</div>
		</AbsoluteFill>
	);
};

/** Length follows the question's narration timeline (scene-local seconds). */
export const calculateQuestionMetadata: CalculateMetadataFunction<QuestionData> = async ({props}) => ({
	durationInFrames: Math.max(1, Math.ceil(sceneSeconds(props) * FPS)),
	props,
});
