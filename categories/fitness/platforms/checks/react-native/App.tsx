// Uses the components the way hybrid.md shows, so the guide's snippet is type-checked too.
import React from 'react';
import { View } from 'react-native';
import { fitness, FitnessIcon, MuscleMap } from './FitnessAssets';

const chest = fitness.exercises.filter((e) => e.group === 'chest');
const exercise = chest[0];
// Present only when the export was made with --animations.
export const animation: string | undefined = exercise.animation;

export default function App() {
  return (
    <View>
      <FitnessIcon name="equipment/dumbbell" color="#222" />
      <MuscleMap view="front" active={exercise.primary_muscles} height={260} />
    </View>
  );
}
