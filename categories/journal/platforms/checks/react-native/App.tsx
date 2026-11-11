// Uses the journal components the way the hybrid guide shows, so the pattern is type-checked.
import React from 'react';
import { Text, View } from 'react-native';
import { currentStreak, dayNumberOf, familiesFor, journalData, JournalIcon, promptOn, type EntryTemplate, type Prompt } from './JournalAssets';

const today = dayNumberOf(new Date());
const prompt: Prompt | undefined = promptOn(journalData.prompts, today);
const review: EntryTemplate = journalData.templates.find((template) => template.id === 'evening-review')!;
// Optional fields must be typed as optional, not missing.
export const hint: string | undefined = review.sections[0].hint;
export const lines: number | undefined = review.sections[0].count;

export default function App() {
  return (
    <View>
      <JournalIcon name="ui/prompt" />
      <Text>{prompt ? prompt.text : 'No prompts'}</Text>
      {journalData.moods.moods.map((mood) => (
        <JournalIcon key={mood.id} name={`moods/${mood.id}`} color="#6741D9" />
      ))}
      {familiesFor(journalData.moods.moods[3]).map((family) => (
        <Text key={family.id}>{family.name}</Text>
      ))}
      <Text>{currentStreak([today - 2, today - 1], today)} days in a row</Text>
      {review.sections.map((section) => (
        <Text key={section.id}>{section.label}</Text>
      ))}
    </View>
  );
}
