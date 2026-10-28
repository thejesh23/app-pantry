// The exported budget data and icons for React Native, drawn with
// react-native-svg from the path data in the export.
//
// Copy the folder from `make export PLATFORM=react-native CATEGORY=budget` to
// ./budget, and AssetIcon.tsx from platforms/react-native/ and budgetMoney.ts
// next to this file.
//
// Type-checked in strict mode by `make check-platforms ONLY=react-native`
// against a real export and the react-native and react-native-svg types.
// The component is type-checked only: it has not been rendered in a running
// app. The arithmetic in budgetMoney.ts is also run under Node.

import React from 'react';

import { AssetIcon, type IconShape } from './AssetIcon';
import { allocate } from './budgetMoney';

import budgetData from './budget/data/budget.json';
import icons from './budget/icons.json';

export { budgetData };
export * from './budgetMoney';

export type SpendingCategory = (typeof budgetData.categories)[number];
export type BudgetTemplate = (typeof budgetData.budget_templates)[number];

/** `<BudgetIcon name="groups/housing" color="#1971C2" />`, `<BudgetIcon name="categories/cart" />` */
export function BudgetIcon({ name, size, color }: { name: string; size?: number; color?: string }) {
  return <AssetIcon shapes={(icons as Record<string, IconShape[]>)[name] ?? []} size={size} color={color} />;
}

/** A template's shares of `income`, one amount per allocation, adding up to `income` exactly. */
export function templateAmounts(template: BudgetTemplate, income: number): number[] {
  return allocate(income, template.allocations.map((item) => item.percent));
}
