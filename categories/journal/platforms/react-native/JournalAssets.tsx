// The exported journal data and icons for React Native, drawn with
// react-native-svg from the path data in the export.
//
// Copy the folder from `make export PLATFORM=react-native CATEGORY=journal` to
// ./journal, and AssetIcon.tsx from platforms/react-native/ and journalDays.ts
// next to this file.
//
// Type-checked in strict mode by `make check-platforms ONLY=react-native`
// against a real export and the react-native and react-native-svg types.
// The component is type-checked only: it has not been rendered in a running
// app. The arithmetic in journalDays.ts is also run under Node.

import React from 'react';

import { AssetIcon, type IconShape } from './AssetIcon';

import journalData from './journal/data/journal.json';
import icons from './journal/icons.json';

export { journalData };
export * from './journalDays';

export type Prompt = (typeof journalData.prompts)[number];
export type EntryTemplate = (typeof journalData.templates)[number];
export type Mood = (typeof journalData.moods.moods)[number];
export type EmotionFamily = (typeof journalData.emotions.families)[number];

/** `<JournalIcon name="moods/good" color="#5C940D" />`, `<JournalIcon name="activities/walk" />` */
export function JournalIcon({ name, size, color }: { name: string; size?: number; color?: string }) {
  return <AssetIcon shapes={(icons as Record<string, IconShape[]>)[name] ?? []} size={size} color={color} />;
}

/** Emotion families to offer after a mood: those with the mood's valence first, then the rest. */
export function familiesFor(mood: Mood): EmotionFamily[] {
  const families = journalData.emotions.families;
  return [...families.filter((family) => family.valence === mood.valence), ...families.filter((family) => family.valence !== mood.valence)];
}
