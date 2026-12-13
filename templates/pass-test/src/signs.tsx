import React from 'react';
import {Img, staticFile} from 'remotion';
import fhwaSignAssets from './fhwaSignAssets.json';
import {COLORS, SignId} from './questionModel';

/**
 * Native vector drawings. Each sign has the shape of its MUTCD class:
 *   warning (W)      yellow diamond, black border
 *   regulatory (R)   white rectangle, black legend (red circle for do-not-enter and no-symbol signs)
 *   stop / yield     red octagon / white triangle with red border
 *   school (S)       fluorescent yellow-green pentagon
 *   advisory plaque  yellow rectangle
 * Shapes and colours follow the class rules in the 2003 MUTCD Rev.1 pages; the 11th Edition body text was not
 * readable, so they are unverified. Symbols are simplified pictograms, not official MUTCD artwork.
 * Legend text uses the MUTCD legend wording where the sign has one.
 * The same component draws the big sign panel and the small sign beside each option.
 */

const YELLOW_GREEN = '#D5F327';
const FONT = 'Arial, Helvetica, sans-serif';

type Shape = 'diamond' | 'rect' | 'octagon' | 'triangle' | 'circle' | 'pentagon' | 'plaque';

const LABEL: Record<SignId, string> = {
	slippery: 'Slippery when wet sign',
	deer: 'Deer crossing sign',
	narrow_bridge: 'Narrow bridge sign',
	y_intersection: 'Y intersection sign',
	bump: 'Bump ahead sign',
	trucks_crossing: 'Truck crossing sign',
	do_not_enter: 'Do not enter sign',
	weight_limit_10t: 'Weight limit 10 tons sign',
	no_trucks: 'No trucks sign',
	slower_keep_right: 'Slower traffic keep right sign',
	pass_with_care: 'Pass with care sign',
	no_turn_on_red: 'No turn on red sign',
	lane_turn_left: 'Left lane must turn left sign',
	stop_here_on_red: 'Stop here on red sign',
	no_turns: 'No turns sign',
	merge: 'Merging traffic sign',
	pavement_ends: 'Pavement ends sign',
	right_turn_ahead: 'Right turn ahead sign',
	right_lane_ends: 'Right lane ends sign',
	low_shoulder: 'Low shoulder ahead sign',
	one_lane_bridge: 'One lane bridge ahead sign',
	exit_speed_25: 'Advisory exit speed 25 mph sign',
	no_outlet: 'No outlet sign',
	added_lane: 'Added lane sign',
	no_ped_crossing: 'No pedestrian crossing sign',
	advisory_35: 'Suggested safe speed 35 mph sign',
	divided_highway: 'Divided highway sign',
	t_intersection: 'T intersection ahead sign',
	yield: 'Yield sign',
	stop: 'Stop sign',
	dead_end: 'Dead end sign',
	traffic_signal: 'Traffic signal ahead sign',
	school_zone: 'School zone sign',
	wrong_way: 'Wrong way sign',
	road_closed: 'Road closed sign',
	emergency_vehicle: 'Emergency vehicle ahead sign',
	railroad: 'Railroad crossing ahead sign',
	hill: 'Hill ahead sign',
	do_not_pass: 'Do not pass sign',
	one_way: 'One way traffic sign',
	no_right_turn: 'No right turn sign',
	cross_road: 'Cross road ahead sign',
	no_parking: 'No parking any time sign',
	no_left_turn: 'No left turn sign',
	divided_highway_ends: 'Divided highway ends sign',
	keep_right_obstruction: 'Keep right of the obstruction sign',
	no_parking_here: 'No parking here sign',
	horses: 'Horses or riders may cross ahead sign',
	lane_ends_merge_left: 'Lane ends, merge left sign',
	lane_ends_left: 'Left lane ends sign',
	detour: 'Detour sign',
	winding_road: 'Winding road ahead sign',
	bicycle_crossing: 'Bicycles may cross ahead sign',
	pedestrian_crossing: 'Pedestrian crossing ahead sign',
	dip: 'Dip ahead sign',
	uneven_lanes: 'Uneven lanes ahead sign',
	stop_ahead: 'Stop ahead sign',
	yield_ahead: 'Yield ahead sign',
};

const SHAPE: Record<SignId, Shape> = {
	slippery: 'diamond', deer: 'diamond', narrow_bridge: 'diamond', y_intersection: 'diamond',
	bump: 'diamond', trucks_crossing: 'diamond',
	do_not_enter: 'circle', weight_limit_10t: 'rect', no_trucks: 'rect', slower_keep_right: 'rect',
	pass_with_care: 'rect', no_turn_on_red: 'rect', lane_turn_left: 'rect', stop_here_on_red: 'rect',
	no_turns: 'rect', merge: 'diamond', pavement_ends: 'diamond', right_turn_ahead: 'diamond',
	right_lane_ends: 'diamond', low_shoulder: 'diamond', one_lane_bridge: 'diamond', exit_speed_25: 'plaque',
	no_outlet: 'diamond', added_lane: 'diamond', no_ped_crossing: 'circle', advisory_35: 'plaque',
	divided_highway: 'diamond', t_intersection: 'diamond', yield: 'triangle', stop: 'octagon',
	dead_end: 'diamond', traffic_signal: 'diamond', school_zone: 'pentagon', wrong_way: 'rect',
	road_closed: 'rect', emergency_vehicle: 'diamond', railroad: 'diamond', hill: 'diamond',
	do_not_pass: 'rect',
	one_way: 'rect',
	no_right_turn: 'circle',
	cross_road: 'diamond', no_parking: 'rect', no_left_turn: 'rect', divided_highway_ends: 'diamond',
	keep_right_obstruction: 'rect', no_parking_here: 'circle', horses: 'diamond', lane_ends_merge_left: 'diamond', lane_ends_left: 'diamond',
	detour: 'diamond', winding_road: 'diamond', bicycle_crossing: 'diamond', pedestrian_crossing: 'diamond',
	dip: 'diamond', uneven_lanes: 'diamond', stop_ahead: 'diamond', yield_ahead: 'diamond',
};

const K = '#111';

/** Legend lines centred in a 200x200 box. `lines` is top to bottom. */
const Legend: React.FC<{lines: string[]; size: number; color?: string; cy?: number}> = ({lines, size, color = K, cy = 100}) => {
	const gap = size * 1.12;
	const top = cy - ((lines.length - 1) * gap) / 2;
	return (
		<g fontFamily={FONT} fontWeight={800} fill={color} textAnchor="middle">
			{lines.map((t, i) => (
				<text key={i} x={100} y={top + i * gap + size * 0.36} fontSize={size}>
					{t}
				</text>
			))}
		</g>
	);
};

const Symbol: React.FC<{sign: SignId}> = ({sign}) => {
	switch (sign) {
		case 'slippery':
			return (
				<g fill={K}>
					<path d="M50 96 L68 74 L120 74 L140 96 L152 102 L152 116 L48 116 L48 102 Z" />
					<circle cx="68" cy="118" r="10" />
					<circle cx="132" cy="118" r="10" />
					<path d="M74 84 L86 84 L86 96 L70 96 Z" fill={COLORS.yellow} />
					<path d="M96 84 L118 84 L128 96 L96 96 Z" fill={COLORS.yellow} />
					<path d="M30 146 q10 -10 20 0 t20 0 t20 0 t20 0 t20 0" fill="none" stroke={K} strokeWidth={7} strokeLinecap="round" />
					<path d="M30 166 q10 -10 20 0 t20 0 t20 0 t20 0 t20 0" fill="none" stroke={K} strokeWidth={7} strokeLinecap="round" />
				</g>
			);
		case 'deer':
			return (
				<g fill={K}>
					<ellipse cx="96" cy="108" rx="40" ry="20" />
					<path d="M122 100 L142 74 L152 78 L138 112 Z" />
					<ellipse cx="150" cy="70" rx="12" ry="9" transform="rotate(-20 150 70)" />
					<rect x="68" y="120" width="9" height="34" rx="3" />
					<rect x="82" y="120" width="9" height="34" rx="3" />
					<rect x="110" y="120" width="9" height="34" rx="3" />
					<rect x="124" y="120" width="9" height="34" rx="3" />
					<path d="M54 102 L44 94 L48 104 Z" />
					<path d="M146 62 L140 42 M140 42 L132 36 M140 42 L144 30 M152 60 L162 46 M162 46 L170 40" fill="none" stroke={K} strokeWidth={4} strokeLinecap="round" />
				</g>
			);
		case 'narrow_bridge':
			return (
				<g fill="none" stroke={K} strokeWidth={12} strokeLinecap="round">
					<path d="M66 156 V78 M134 156 V78" />
					<path d="M50 78 H150" />
					<path d="M80 78 Q100 52 120 78" />
				</g>
			);
		case 'y_intersection':
			return (
				<g fill="none" stroke={K} strokeWidth={14} strokeLinecap="round" strokeLinejoin="round">
					<path d="M100 158 V110 L64 52 M100 110 L136 52" />
				</g>
			);
		case 'merge':
			return (
				<g fill="none" stroke={K} strokeWidth={12} strokeLinecap="round" strokeLinejoin="round">
					<path d="M70 160 V110 L100 80 L130 50" />
					<path d="M130 160 V110 L100 80" />
				</g>
			);
		case 'pavement_ends':
			return (
				<g fill="none" stroke={K} strokeWidth={10} strokeLinecap="round">
					<path d="M60 150 L92 62" />
					<path d="M140 150 L108 62" />
					<path d="M100 150 V96" strokeDasharray="0" />
				</g>
			);
		case 'right_turn_ahead':
			return (
				<g fill="none" stroke={K} strokeWidth={14} strokeLinecap="round" strokeLinejoin="round">
					<path d="M60 160 V110 Q60 84 90 84 H130" />
					<path d="M116 66 L134 84 L116 102" />
				</g>
			);
		case 'right_lane_ends':
			return (
				<g fill="none" stroke={K} strokeWidth={12} strokeLinecap="round">
					<path d="M66 160 V60" />
					<path d="M110 160 L134 60" strokeDasharray="14 10" />
				</g>
			);
		case 'low_shoulder':
			return (
				<g fill="none" stroke={K} strokeWidth={10} strokeLinecap="round">
					<path d="M40 110 H160" />
					<path d="M40 136 H160" strokeDasharray="20 12" />
					<path d="M100 60 V96" />
					<path d="M92 88 L100 98 L108 88" />
				</g>
			);
		case 'one_lane_bridge':
			return (
				<g fill="none" stroke={K} strokeWidth={10} strokeLinecap="round">
					<path d="M70 66 V148 M130 66 V148" />
					<path d="M60 96 Q100 72 140 96" />
					<path d="M80 136 H120" />
				</g>
			);
		case 'exit_speed_25':
			return null;
		case 'no_outlet':
			return null;
		case 'added_lane':
			return (
				<g fill="none" stroke={K} strokeWidth={12} strokeLinecap="round">
					<path d="M66 160 V60" />
					<path d="M134 160 V60" />
					<path d="M100 160 V96" strokeDasharray="14 10" />
				</g>
			);
		case 'divided_highway':
			return (
				<g fill={K}>
					<path d="M90 57 H110 V91 C110 105 106 112 100 115 C94 112 90 105 90 91 Z" />
					<path d="M121 76 L135 57 L149 76 H141 V96 Q141 119 118 145 L109 137 Q129 114 129 96 V76 Z" />
					<path d="M50 120 H58 V97 Q58 75 72 58 L81 65 Q70 79 70 97 V120 H78 L64 139 Z" />
				</g>
			);
		case 'lane_ends_left':
			return (
				<g fill="none" stroke={K} strokeWidth={10}>
					<path d="M117 151 V49" />
					<path d="M56 151 V127 C56 113 62 107 69 101 C76 95 83 88 83 73 V49" />
					<path d="M84 151 V109" strokeWidth={5} strokeDasharray="7 5" />
				</g>
			);
		case 't_intersection':
			return (
				<g fill="none" stroke={K} strokeWidth={14} strokeLinecap="round" strokeLinejoin="round">
					<path d="M46 80 H154" />
					<path d="M100 80 V160" />
				</g>
			);
		case 'dead_end':
			return null;
		case 'traffic_signal':
			return (
				<g>
					<rect x="82" y="46" width="36" height="96" rx="8" fill={K} />
					<circle cx="100" cy="68" r="10" fill={COLORS.red} />
					<circle cx="100" cy="100" r="10" fill={COLORS.yellow} />
					<circle cx="100" cy="128" r="10" fill={COLORS.green} />
				</g>
			);
		case 'emergency_vehicle':
			return (
				<g fill={K}>
					<rect x="52" y="96" width="96" height="44" rx="6" />
					<path d="M92 96 V140" stroke={COLORS.yellow} strokeWidth={6} />
					<path d="M70 118 H114" stroke={COLORS.yellow} strokeWidth={6} />
					<circle cx="72" cy="144" r="9" />
					<circle cx="128" cy="144" r="9" />
				</g>
			);
		case 'hill':
			return (
				<g fill="none" stroke={K} strokeWidth={12} strokeLinejoin="round" strokeLinecap="round">
					<path d="M40 150 L100 58 L160 150" />
				</g>
			);
		case 'railroad':
			return null;
		default:
			return null;
	}
};

/** Legend-only text for each sign (lines and size), plus the drawing for symbol-only signs. */
const TEXT: Partial<Record<SignId, {lines: string[]; size: number; color?: string; cy?: number}>> = {
	bump: {lines: ['BUMP'], size: 43},
	trucks_crossing: {lines: ['TRUCK', 'CROSSING'], size: 22},
	dead_end: {lines: ['DEAD', 'END'], size: 36},
	railroad: {lines: ['RR'], size: 60},
	exit_speed_25: {lines: ['EXIT', '25 MPH'], size: 30},
	no_outlet: {lines: ['NO', 'OUTLET'], size: 25},
	stop: {lines: ['STOP'], size: 46, color: '#FFFFFF'},
	yield: {lines: ['YIELD'], size: 34, color: COLORS.red, cy: 110},
	do_not_pass: {lines: ['DO NOT', 'PASS'], size: 26},
	road_closed: {lines: ['ROAD', 'CLOSED'], size: 28},
	wrong_way: {lines: ['WRONG', 'WAY'], size: 28},
	weight_limit_10t: {lines: ['WEIGHT', 'LIMIT', '10', 'TONS'], size: 24},
	no_trucks: {lines: ['NO', 'TRUCKS'], size: 28},
	slower_keep_right: {lines: ['SLOWER', 'KEEP RIGHT'], size: 22},
	pass_with_care: {lines: ['PASS WITH', 'CARE'], size: 24},
	no_turn_on_red: {lines: ['NO TURN', 'ON RED'], size: 24},
	lane_turn_left: {lines: ['LEFT LANE', 'MUST TURN', 'LEFT'], size: 20},
	stop_here_on_red: {lines: ['STOP HERE', 'ON RED'], size: 24},
	no_turns: {lines: ['NO TURNS'], size: 28},
	advisory_35: {lines: ['SPEED', '35 MPH'], size: 30},
	/* Text-legend stand-ins for the signs added for PT_LONG_01. Shapes follow the MUTCD class;
	   the legends are plain text, not the official pictograms. */
	cross_road: {lines: ['CROSS', 'ROAD'], size: 30},
	no_parking: {lines: ['NO PARKING', 'ANY TIME'], size: 20},
	no_left_turn: {lines: ['NO LEFT', 'TURN'], size: 26},
	divided_highway_ends: {lines: ['DIVIDED', 'ENDS'], size: 30},
	keep_right_obstruction: {lines: ['KEEP', 'RIGHT'], size: 30},
	no_parking_here: {lines: ['P'], size: 70},
	horses: {lines: ['HORSE', 'CROSSING'], size: 22},
	lane_ends_merge_left: {lines: ['LANE ENDS', 'MERGE LEFT'], size: 19},
	detour: {lines: ['DETOUR'], size: 30},
	winding_road: {lines: ['WINDING', 'ROAD'], size: 28},
	bicycle_crossing: {lines: ['BIKE', 'CROSSING'], size: 24},
	pedestrian_crossing: {lines: ['PED', 'CROSSING'], size: 26},
	dip: {lines: ['DIP'], size: 60},
	uneven_lanes: {lines: ['UNEVEN', 'LANES'], size: 26},
	stop_ahead: {lines: ['STOP', 'AHEAD'], size: 30},
	yield_ahead: {lines: ['YIELD', 'AHEAD'], size: 28},
};

/** Symbol plus optional legend, on the right ground for each sign's shape. */
const Art: React.FC<{sign: SignId}> = ({sign}) => {
	const shape = SHAPE[sign];
	const text = TEXT[sign];
	const sym = <Symbol sign={sign} />;

	if (sign === 'do_not_enter') {
		return (
			<g>
				<circle cx={100} cy={100} r={86} fill="#C8102E" stroke="#FFFFFF" strokeWidth={6} />
				<rect x={40} y={86} width={120} height={28} fill="#FFFFFF" />
			</g>
		);
	}
	if (sign === 'one_way') {
		return (
			<g>
				<rect x={7} y={68} width={186} height={64} rx={6} fill="#FFFFFF" stroke={K} strokeWidth={2} />
				<rect x={11} y={72} width={178} height={56} rx={4} fill={K} />
				<path d="M23 85 H148 V76 L180 100 L148 124 V115 H23 Z" fill="#FFFFFF" />
				<Legend lines={['ONE WAY']} size={23} color={K} />
			</g>
		);
	}
	if (sign === 'no_parking_here') {
		return (
			<g>
				<rect x={8} y={8} width={184} height={184} rx={8} fill="#FFFFFF" stroke={K} strokeWidth={4} />
				<text x={100} y={143} textAnchor="middle" fontFamily="Arial Black, Arial" fontWeight={900} fontSize={120} fill={K}>P</text>
				<circle cx={100} cy={100} r={73} fill="none" stroke="#C8102E" strokeWidth={13} />
				<path d="M49 49 L151 151" stroke="#C8102E" strokeWidth={14} strokeLinecap="round" />
			</g>
		);
	}
	if (sign === 'no_right_turn') {
		return (
			<g>
				<rect x={8} y={8} width={184} height={184} rx={8} fill="#FFFFFF" stroke={K} strokeWidth={4} />
				<circle cx={100} cy={100} r={72} fill="#FFFFFF" stroke="#C8102E" strokeWidth={12} />
				{/* Right-turn arrow in black, crossed out in red */}
				<path d="M68 147 V105 Q68 76 97 76 H116 V58 L147 86 L116 114 V96 H97 Q88 96 88 105 V147 Z" fill={K} />
				<path d="M49 49 L151 151" stroke="#C8102E" strokeWidth={14} strokeLinecap="round" />
			</g>
		);
	}
	if (sign === 'no_ped_crossing') {
		return (
			<g>
				<circle cx={100} cy={100} r={86} fill="#FFFFFF" stroke="#C8102E" strokeWidth={14} />
				<circle cx={100} cy={72} r={13} fill={K} />
				<path d="M88 92 H112 V134 H104 V112 H96 V134 H88 Z" fill={K} />
				<path d="M48 152 L152 48" stroke="#C8102E" strokeWidth={14} strokeLinecap="round" />
			</g>
		);
	}
	if (sign === 'wrong_way') {
		return (
			<g>
				<rect x={12} y={41} width={176} height={118} rx={6} fill="#C8102E" stroke="#FFFFFF" strokeWidth={6} />
				<Legend lines={['WRONG', 'WAY']} size={32} color="#FFFFFF" cy={100} />
			</g>
		);
	}
	if (sign === 'weight_limit_10t') {
		return (
			<g>
				<rect x={37} y={19} width={126} height={162} rx={7} fill="#FFFFFF" stroke={K} strokeWidth={5} />
				<Legend lines={text?.lines ?? []} size={24} color={K} cy={100} />
			</g>
		);
	}
	if (sign === 'no_trucks' || sign === 'no_turns' || sign === 'no_turn_on_red' || sign === 'do_not_pass' || sign === 'pass_with_care' || sign === 'slower_keep_right' || sign === 'lane_turn_left' || sign === 'stop_here_on_red' || sign === 'road_closed') {
		return (
			<g>
				<rect x={14} y={44} width={172} height={112} fill="#FFFFFF" stroke={K} strokeWidth={6} />
				<Legend lines={text?.lines ?? []} size={text?.size ?? 24} color={text?.color ?? K} cy={100} />
			</g>
		);
	}
	if (sign === 'yield') {
		return (
			<g>
				<polygon points="100,176 22,40 178,40" fill="#FFFFFF" stroke="#C8102E" strokeWidth={14} strokeLinejoin="round" />
				<Legend lines={['YIELD']} size={20} color={K} cy={106} />
			</g>
		);
	}
	if (sign === 'stop') {
		return (
			<g>
				<polygon points="66,8 134,8 192,66 192,134 134,192 66,192 8,134 8,66" fill="#C8102E" stroke="#FFFFFF" strokeWidth={8} strokeLinejoin="round" />
				<Legend lines={['STOP']} size={46} color="#FFFFFF" cy={100} />
			</g>
		);
	}
	if (sign === 'school_zone') {
		return (
			<g fill={K}>
				<polygon points="100,9 189,77 189,185 11,185 11,77" fill={YELLOW_GREEN} stroke={K} strokeWidth={7} strokeLinejoin="round" />
				<circle cx={83} cy={75} r={10} />
				<circle cx={127} cy={92} r={9} />
				<path d="M77 90 L92 90 L103 111 L118 116 L115 124 L96 117 L90 108 L89 127 L105 156 L94 162 L80 136 L73 160 L61 156 L71 123 L73 103 L61 119 L53 115 L66 94 Z" />
				<path d="M122 105 H133 L143 120 L156 124 L153 133 L139 129 L133 122 L132 137 L145 159 L135 164 L123 144 L114 164 L105 159 L116 134 L117 119 L109 129 L102 125 L111 111 Z" />
				<rect x={61} y={100} width={12} height={19} rx={3} />
			</g>
		);
	}
	// Generic text-legend shapes for the PT_LONG_01 signs (no pictogram).
	if (shape === 'rect' && text) {
		return (
			<g>
				<rect x={14} y={44} width={172} height={112} fill="#FFFFFF" stroke={K} strokeWidth={6} />
				<Legend lines={text.lines} size={text.size} color={text.color ?? K} cy={100} />
			</g>
		);
	}
	if (shape === 'circle' && text) {
		return (
			<g>
				<circle cx={100} cy={100} r={86} fill="#FFFFFF" stroke="#C8102E" strokeWidth={14} />
				<Legend lines={text.lines} size={text.size} color={K} cy={100} />
				<path d="M48 152 L152 48" stroke="#C8102E" strokeWidth={14} strokeLinecap="round" />
			</g>
		);
	}
	if (shape === 'plaque') {
		return (
			<g>
				<rect x={20} y={56} width={160} height={88} fill={COLORS.yellow} stroke={K} strokeWidth={8} />
				<Legend lines={text?.lines ?? []} size={text?.size ?? 24} color={K} cy={100} />
			</g>
		);
	}
	// Diamond warnings with symbol or legend text.
	if (shape === 'diamond') {
		return (
			<g>
				<polygon points="100,6 194,100 100,194 6,100" fill={COLORS.yellow} stroke={K} strokeWidth={8} strokeLinejoin="round" />
				{text && text.lines.length > 0 ? <Legend lines={text.lines} size={text.size} color={K} cy={100} /> : sym}
			</g>
		);
	}
	return <g>{sym}</g>;
};

export const SignArt: React.FC<{sign: SignId; size: number}> = ({sign, size}) => {
	const asset = (fhwaSignAssets as Partial<Record<SignId, {file?: string}>>)[sign];
	if (asset) {
		return <Img src={staticFile(`fhwa-signs/${asset.file ?? sign + '.png'}`)} alt={LABEL[sign]} style={{width: size, height: size, objectFit: 'contain'}} />;
	}
	return (
	<svg width={size} height={size} viewBox="0 0 200 200" aria-label={LABEL[sign]}>
		<Art sign={sign} />
	</svg>
	);
};
