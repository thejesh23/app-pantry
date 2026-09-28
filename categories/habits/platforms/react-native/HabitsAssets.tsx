// The exported habits data and its icons for React Native, drawn with
// react-native-svg from the path data in the export.
//
// Copy the folder from `make export PLATFORM=react-native CATEGORY=habits` to
// ./habits, and AssetIcon.tsx from platforms/react-native/ next to this file.
//
// Type-checked in strict mode by `make check-platforms ONLY=react-native`
// against a real export and the react-native and react-native-svg types.
// Type-checked only: it has not been rendered in a running app.

import React from 'react';

import { AssetIcon, type IconShape } from './AssetIcon';

import habitsData from './habits/data/habits.json';
import icons from './habits/icons.json';

export { habitsData };

export type Habit = (typeof habitsData.habits)[number];

/** `<HabitsIcon name="habits/water" color="#2B8A3E" />`, `<HabitsIcon name="areas/sleep" />` */
export function HabitsIcon({ name, size, color }: { name: string; size?: number; color?: string }) {
  return <AssetIcon shapes={(icons as Record<string, IconShape[]>)[name] ?? []} size={size} color={color} />;
}

/** "8 glasses", "10 minutes", "At most 2 cups" or "Done or not". */
export function targetText(habit: Habit, target?: number): string {
  const value = target ?? habit.target ?? 0;
  let amount: string;
  if (habit.tracking === 'duration') {
    amount = `${value} minute${value === 1 ? '' : 's'}`;
  } else if (habit.tracking === 'count') {
    const unit = habitsData.units.units.find((u) => u.id === habit.unit);
    amount = `${value.toLocaleString('en-US')} ${(value === 1 ? unit?.name : unit?.plural) ?? ''}`;
  } else {
    return 'Done or not';
  }
  return habit.kind === 'quit' ? `At most ${amount}` : amount;
}

/** The colour an area's habits are tinted with, for a light or dark background. */
export function areaColor(areaId: string, scheme: 'light' | 'dark' = 'light'): string {
  const area = habitsData.areas.areas.find((a) => a.id === areaId);
  const entry = habitsData.palette.colors.find((c) => c.id === area?.color);
  return entry ? entry[scheme] : '#000000';
}
