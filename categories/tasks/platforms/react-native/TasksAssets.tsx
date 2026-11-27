// The exported tasks data and icons for React Native, drawn with
// react-native-svg from the path data in the export.
//
// Copy the folder from `make export PLATFORM=react-native CATEGORY=tasks` to
// ./tasks, and AssetIcon.tsx from platforms/react-native/ and tasksLogic.ts
// next to this file.
//
// Type-checked in strict mode by `make check-platforms ONLY=react-native`
// against a real export and the react-native and react-native-svg types.
// The component is type-checked only: it has not been rendered in a running
// app. The arithmetic in tasksLogic.ts is also run under Node.

import React from 'react';

import { AssetIcon, type IconShape } from './AssetIcon';
import { dueBucket, inSmartList, quadrant, quickAdd, type QuickAddResult, type TaskState } from './tasksLogic';

import tasksData from './tasks/data/tasks.json';
import icons from './tasks/icons.json';

export { tasksData };
export * from './tasksLogic';

export type ListTemplate = (typeof tasksData.templates)[number];
/** One item of a template. A checklist or routine item may have a `section`; a project item has an `offset` in days from the anchor date. */
export type TemplateItem = { text: string; section?: string; offset?: number };
export type Priority = (typeof tasksData.priorities.priorities)[number];
export type DueBucket = (typeof tasksData.due_buckets.buckets)[number];
export type SmartList = (typeof tasksData.smart_lists.lists)[number];
export type Recurrence = (typeof tasksData.recurrences.recurrences)[number];

/** `<TasksIcon name="priorities/high" color="#E03131" />`, `<TasksIcon name="lists/groceries" />` */
export function TasksIcon({ name, size, color }: { name: string; size?: number; color?: string }) {
  return <AssetIcon shapes={(icons as Record<string, IconShape[]>)[name] ?? []} size={size} color={color} />;
}

/** Reads a due date, a priority and tags off the end of a task as it is typed. */
export function readTask(text: string, today: number): QuickAddResult {
  return quickAdd(tasksData.quick_add, text, today);
}

/** The due bucket a task belongs to. `due` is a day number, or null for no date. */
export function bucketFor(due: number | null, today: number): DueBucket | undefined {
  const id = dueBucket(tasksData.due_buckets.buckets, due, today);
  return tasksData.due_buckets.buckets.find((bucket) => bucket.id === id);
}

/** The id of the quadrant of the urgent-important matrix a task falls in. */
export function quadrantFor(due: number | null, today: number, priority: string): string | undefined {
  return quadrant(tasksData.matrix, tasksData.priorities.priorities, due, today, priority);
}

/** The smart lists a task belongs to. */
export function smartListsFor(task: TaskState, today: number): SmartList[] {
  return tasksData.smart_lists.lists.filter((list) => inSmartList(list.filter, tasksData.due_buckets.buckets, task, today));
}
