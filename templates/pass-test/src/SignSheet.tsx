import React from 'react';
import {SignArt} from './signs';
import type {SignId} from './questionModel';

export const SIGN_SHEET_WIDTH = 1650;
export const SIGN_SHEET_HEIGHT = 2260;

// Intended MUTCD codes. The images are production source drawings under review.
const SIGNS: ReadonlyArray<{id: SignId; code: string; name: string}> = [
	{"id": "pass_with_care", "code": "R4-2", "name": "Pass With Care"},
	{"id": "do_not_pass", "code": "R4-1", "name": "Do Not Pass"},
	{"id": "no_right_turn", "code": "R3-1", "name": "No Right Turn"},
	{"id": "lane_turn_left", "code": "R3-7", "name": "Left Lane Must Turn Left"},
	{"id": "no_ped_crossing", "code": "R9-3", "name": "No Pedestrian Crossing"},
	{"id": "no_trucks", "code": "R5-2", "name": "No Trucks"},
	{"id": "advisory_35", "code": "W13-1P", "name": "Advisory Speed"},
	{"id": "divided_highway", "code": "W6-1", "name": "Divided Highway"},
	{"id": "t_intersection", "code": "W2-4", "name": "T Intersection"},
	{"id": "deer", "code": "W11-3", "name": "Deer Crossing"},
	{"id": "cross_road", "code": "W2-1", "name": "Cross Road"},
	{"id": "railroad", "code": "W10-1", "name": "Grade Crossing Advance Warning"},
	{"id": "right_turn_ahead", "code": "W1-1R", "name": "Right Turn Ahead"},
	{"id": "bump", "code": "W8-1", "name": "Bump"},
	{"id": "added_lane", "code": "W4-3", "name": "Added Lane"},
	{"id": "no_parking", "code": "R7-1", "name": "No Parking Any Time"},
	{"id": "no_left_turn", "code": "R3-2", "name": "No Left Turn"},
	{"id": "wrong_way", "code": "R5-1a", "name": "Wrong Way"},
	{"id": "divided_highway_ends", "code": "W6-2", "name": "Divided Highway Ends"},
	{"id": "school_zone", "code": "S1-1", "name": "School"},
	{"id": "keep_right_obstruction", "code": "R4-7", "name": "Keep Right"},
	{"id": "no_parking_here", "code": "R8-3", "name": "No Parking (symbol)"},
	{"id": "yield", "code": "R1-2", "name": "Yield"},
	{"id": "stop", "code": "R1-1", "name": "Stop"},
	{"id": "weight_limit_10t", "code": "R12-1", "name": "Weight Limit"},
	{"id": "one_way", "code": "R6-1R", "name": "One Way (right)"},
	{"id": "slower_keep_right", "code": "R4-3", "name": "Slower Traffic Keep Right"},
	{"id": "narrow_bridge", "code": "W5-2", "name": "Narrow Bridge"},
	{"id": "dead_end", "code": "W14-1", "name": "Dead End"},
	{"id": "horses", "code": "W11-7", "name": "Equestrian"},
	{"id": "pavement_ends", "code": "W8-3", "name": "Pavement Ends"},
	{"id": "y_intersection", "code": "W2-5", "name": "Y Intersection"},
	{"id": "do_not_enter", "code": "R5-1", "name": "Do Not Enter"},
	{"id": "hill", "code": "W7-1", "name": "Hill"},
	{"id": "slippery", "code": "W8-5", "name": "Slippery When Wet"},
	{"id": "lane_ends_left", "code": "W4-2L", "name": "Lane Ends (left)"},
	{"id": "right_lane_ends", "code": "W4-2R", "name": "Lane Ends (right)"},
	{"id": "low_shoulder", "code": "W8-9", "name": "Low Shoulder"},
	{"id": "one_lane_bridge", "code": "W5-3", "name": "One Lane Bridge"},
	{"id": "exit_speed_25", "code": "W13-2", "name": "Advisory Exit Speed"},
	{"id": "no_outlet", "code": "W14-2", "name": "No Outlet"},
	{"id": "no_turns", "code": "R3-3", "name": "No Turns"},
	{"id": "traffic_signal", "code": "W3-3", "name": "Signal Ahead"},
	{"id": "no_turn_on_red", "code": "R10-11", "name": "No Turn On Red"},
	{"id": "stop_here_on_red", "code": "R10-6", "name": "Stop Here On Red"},
	{"id": "detour", "code": "M4-8P", "name": "Detour"},
	{"id": "winding_road", "code": "W1-5", "name": "Winding Road"},
	{"id": "bicycle_crossing", "code": "W11-1", "name": "Bicycle"},
	{"id": "merge", "code": "W4-1", "name": "Merge"},
	{"id": "trucks_crossing", "code": "W8-6", "name": "Truck Crossing"},
	{"id": "dip", "code": "W8-2", "name": "Dip"},
	{"id": "uneven_lanes", "code": "W8-11", "name": "Uneven Lanes"},
	{"id": "stop_ahead", "code": "W3-1", "name": "Stop Ahead"},
	{"id": "yield_ahead", "code": "W3-2", "name": "Yield Ahead"},
	{"id": "pedestrian_crossing", "code": "W11-2", "name": "Pedestrian Crossing"},
];

export const SignSheet: React.FC = () => (
	<div style={{width: SIGN_SHEET_WIDTH, height: SIGN_SHEET_HEIGHT, background: '#fff', padding: '26px 25px', boxSizing: 'border-box', fontFamily: 'Arial', color: '#141b27'}}>
		<h1 style={{margin: '0 0 20px', fontSize: 30}}>PASS TEST · 55 source signs for FHWA comparison</h1>
		<div style={{display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gridAutoRows: 195, gap: 2}}>
			{SIGNS.map(({id, code, name}) => (
				<div key={id} style={{border: '1px solid #d8dce2', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center'}}>
					<SignArt sign={id} size={138} />
					<div style={{fontSize: 19, fontWeight: 700}}>{code}</div>
					<div style={{fontSize: 17}}>{name}</div>
				</div>
			))}
		</div>
	</div>
);

const SAMPLE_SIGNS = SIGNS.filter(({id}) => ['weight_limit_10t', 'slower_keep_right', 'trucks_crossing'].includes(id));

export const SignReadability: React.FC = () => (
	<div style={{background: '#101827', color: '#fff', width: 1080, height: 740, padding: '34px 50px', boxSizing: 'border-box', fontFamily: 'Arial'}}>
		<h1 style={{margin: '0 0 18px', fontSize: 28}}>PASS TEST · answer-option sign legibility</h1>
		<div style={{display: 'grid', gridTemplateColumns: '1fr 220px 220px', alignItems: 'center', gap: 14, fontSize: 25}}>
			<div>Source sign</div><div>132 px preview</div><div>110 px long</div>
			{SAMPLE_SIGNS.map(({id, code, name}) => (
				<React.Fragment key={id}>
					<div><strong>{code}</strong><br />{name}</div>
					<div style={{height: 166, display: 'flex', alignItems: 'center'}}><SignArt sign={id} size={132} /></div>
					<div style={{height: 166, display: 'flex', alignItems: 'center'}}><SignArt sign={id} size={110} /></div>
				</React.Fragment>
			))}
		</div>
	</div>
);
