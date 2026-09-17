// An icon from any exported category, drawn with react-native-svg from the
// path data in the export's icons.json. Shared by every category's code.
//
//     import icons from './fitness/icons.json';
//     <AssetIcon shapes={icons['equipment/dumbbell']} color="#222" />
//
// Type-checked in strict mode by `make check-platforms ONLY=react-native`.
// Type-checked only: it has not been rendered in a running app.

import React from 'react';
import Svg, { Path } from 'react-native-svg';

export type IconShape = {
  d: string;
  fill: boolean;
  stroke: boolean;
  stroke_width: number;
  linecap: string;
  linejoin: string;
  opacity: number;
};

export function AssetIcon({ shapes, size = 24, color = '#000' }: { shapes: IconShape[]; size?: number; color?: string }) {
  return (
    <Svg width={size} height={size} viewBox="0 0 24 24">
      {shapes.map((shape, index) => (
        <Path
          key={index}
          d={shape.d}
          opacity={shape.opacity}
          fill={shape.fill ? color : 'none'}
          stroke={shape.stroke ? color : 'none'}
          strokeWidth={shape.stroke_width}
          strokeLinecap={shape.linecap as 'butt' | 'round' | 'square'}
          strokeLinejoin={shape.linejoin as 'miter' | 'round' | 'bevel'}
        />
      ))}
    </Svg>
  );
}
