// Uses the habits components the way the hybrid guide shows, so the pattern is type-checked.
import React from 'react';
import { Text, View } from 'react-native';
import { areaColor, habitsData, HabitsIcon, targetText, type Habit } from './HabitsAssets';

const nutrition: Habit[] = habitsData.habits.filter((habit) => habit.area === 'nutrition');
// Optional fields must be typed as optional, not missing.
export const weekly: number | undefined = nutrition[0].times_per_week;
export const unit: string | undefined = nutrition[0].unit;

export default function App() {
  return (
    <View>
      <HabitsIcon name="areas/nutrition" />
      {nutrition.map((habit) => (
        <View key={habit.id}>
          <HabitsIcon name={`habits/${habit.icon}`} color={areaColor(habit.area, 'dark')} />
          <Text>
            {habit.name}: {targetText(habit)}
          </Text>
        </View>
      ))}
    </View>
  );
}
