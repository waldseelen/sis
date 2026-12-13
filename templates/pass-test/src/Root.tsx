import React from 'react';
import {CalculateMetadataFunction, Composition} from 'remotion';
import {PassTestLong, LongProps} from './PassTestLong';
import {PassTestQuestion, calculateQuestionMetadata} from './PassTestQuestion';
import {FPS, HEIGHT, QuestionData, WIDTH} from './questionModel';
import {SIGN_SHEET_HEIGHT, SIGN_SHEET_WIDTH, SignReadability, SignSheet} from './SignSheet';
import sampleLong from './data/sample_long.json';
import sampleShort from './data/sample_short.json';

// The sample data (no sound) is only for opening the Studio; builds pass their own --props.
const longDefaults = sampleLong as unknown as LongProps;
const shortDefaults = sampleShort as unknown as QuestionData;

const calculateLongMetadata: CalculateMetadataFunction<LongProps> = ({props}) => ({
	durationInFrames: Math.max(1, Math.round(props.totalSeconds * FPS)),
});

export const RemotionRoot: React.FC = () => (
	<>
		{/* 16:9 long video, props from build_long.py */}
		<Composition
			id="PassTestLong"
			component={PassTestLong}
			durationInFrames={30 * FPS}
			fps={FPS}
			width={1920}
			height={1080}
			defaultProps={longDefaults}
			calculateMetadata={calculateLongMetadata}
		/>
		{/* 9:16 Short, props from make_short.py */}
		<Composition
			id="PassTestQuestion"
			component={PassTestQuestion}
			durationInFrames={30 * FPS}
			fps={FPS}
			width={WIDTH}
			height={HEIGHT}
			defaultProps={shortDefaults}
			calculateMetadata={calculateQuestionMetadata}
		/>
		{/* Every sign on one page, for the visual review of the signs */}
		<Composition id="SignSheet" component={SignSheet} durationInFrames={1} fps={FPS} width={SIGN_SHEET_WIDTH} height={SIGN_SHEET_HEIGHT} />
		<Composition id="SignReadability" component={SignReadability} durationInFrames={1} fps={FPS} width={1080} height={740} />
	</>
);
