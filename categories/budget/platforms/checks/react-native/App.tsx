// Uses the budget components the way the hybrid guide shows, so the pattern is type-checked.
import React from 'react';
import { Text, View } from 'react-native';
import { budgetData, BudgetIcon, decimalText, suggestCategory, templateAmounts, type BudgetTemplate, type SpendingCategory } from './BudgetAssets';

const balanced: BudgetTemplate = budgetData.budget_templates.find((template) => template.id === 'balanced')!;
const amounts = templateAmounts(balanced, 300000);
const suggestion: SpendingCategory | undefined = suggestCategory(budgetData.categories, 'Coffee with Sam');
// Optional fields must be typed as optional, not missing.
export const method: string | undefined = balanced.method;
export const bucket: string | undefined = budgetData.groups.groups[0].bucket;

export default function App() {
  return (
    <View>
      <BudgetIcon name="ui/budget" />
      <Text>{balanced.name}</Text>
      {balanced.allocations.map((item, index) => (
        <View key={item.group}>
          <BudgetIcon name={`groups/${item.group}`} color="#087F5B" />
          <Text>{decimalText(amounts[index], 2)}</Text>
        </View>
      ))}
      <Text>{suggestion ? suggestion.name : 'No suggestion'}</Text>
    </View>
  );
}
