// Icons and the muscle map for React Native, drawn with react-native-svg from
// the path data in the export. No SVG transformer or Metro config is needed.
//
// Copy the folder from `make export PLATFORM=react-native` to ./fitness.
//
// Type-checked in strict mode by `make check-platforms ONLY=react-native`
// against a real export and the react-native and react-native-svg types.
// Type-checked only: it has not been rendered in a running app.

import React from 'react';
import Svg, { Path } from 'react-native-svg';

import fitness from './fitness/data/fitness.json';
import icons from './fitness/icons.json';
import muscleMap from './fitness/data/muscle-map.json';

export { fitness };

type IconShape = {
  d: string;
  fill: boolean;
  stroke: boolean;
  stroke_width: number;
  linecap: 'butt' | 'round' | 'square';
  linejoin: 'miter' | 'round' | 'bevel';
  opacity: number;
};

/** `<FitnessIcon name="equipment/dumbbell" color="#222" />` */
export function FitnessIcon({ name, size = 24, color = '#000' }: { name: string; size?: number; color?: string }) {
  const shapes = (icons as Record<string, IconShape[]>)[name] ?? [];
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
          strokeLinecap={shape.linecap}
          strokeLinejoin={shape.linejoin}
        />
      ))}
    </Svg>
  );
}

type MapShape = { id: string | null; role: string; name?: string | null; d: string; stroke_width?: number };
type MapView = { view_box: number[]; shapes: MapShape[] };

/** `<MuscleMap view="front" active={exercise.primary_muscles} height={280} />` */
export function MuscleMap({ view, active = [], height = 280 }: { view: 'front' | 'back'; active?: string[]; height?: number }) {
  const colors = muscleMap.colors as Record<string, string>;
  const body = (muscleMap.views as Record<string, MapView>)[view];
  const [, , boxWidth, boxHeight] = body.view_box;
  return (
    <Svg height={height} width={(height * boxWidth) / boxHeight} viewBox={body.view_box.join(' ')}>
      {body.shapes.map((shape, index) => {
        if (shape.role === 'limb') {
          return <Path key={index} d={shape.d} fill="none" stroke={colors.base} strokeWidth={shape.stroke_width ?? 1} strokeLinecap="round" />;
        }
        if (shape.role === 'muscle' || shape.role === 'region') {
          const isActive = shape.role === 'muscle' && shape.id !== null && active.includes(shape.id);
          return (
            <Path
              key={index}
              d={shape.d}
              fill={isActive ? colors.active : colors.muscle}
              stroke={colors.outline}
              strokeWidth={muscleMap.outline_width}
              strokeLinejoin="round"
            />
          );
        }
        return <Path key={index} d={shape.d} fill={colors[shape.role] ?? colors.base} />;
      })}
    </Svg>
  );
}
