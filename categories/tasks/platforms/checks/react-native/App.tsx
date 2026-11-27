// Uses the tasks components the way the hybrid guide shows, so the pattern is type-checked.
import React from 'react';
import { Text, View } from 'react-native';
import { bucketFor, dayNumberOf, nextOccurrence, percentDone, readTask, smartListsFor, tasksData, TasksIcon, type ListTemplate, type Recurrence, type TemplateItem } from './TasksAssets';

const today = dayNumberOf(new Date());
const task = readTask('Pay rent by friday !high #home', today);
const weekly: Recurrence = tasksData.recurrences.recurrences.find((item) => item.id === 'weekly')!;
const moving: ListTemplate = tasksData.templates.find((template) => template.id === 'moving-house')!;
const items: readonly TemplateItem[] = moving.items;
// Optional fields must be typed as optional, not missing.
export const offset: number | undefined = items[0].offset;
export const section: string | undefined = items[0].section;
export const recurrence: string | undefined = moving.recurrence;

export default function App() {
  return (
    <View>
      <TasksIcon name={`priorities/${task.priority ?? 'none'}`} color="#E03131" />
      <Text>{task.title}</Text>
      <Text>{bucketFor(task.due, today)?.name}</Text>
      {smartListsFor({ done: false, due: task.due, priority: task.priority ?? 'none', inList: false }, today).map((list) => (
        <TasksIcon key={list.id} name={`smart-lists/${list.id}`} />
      ))}
      <Text>Repeats next on day {nextOccurrence(weekly.rule, today, today)}</Text>
      <Text>{percentDone(2, 3)}% done</Text>
      {items.map((item) => (
        <Text key={item.text}>{item.text}</Text>
      ))}
    </View>
  );
}
