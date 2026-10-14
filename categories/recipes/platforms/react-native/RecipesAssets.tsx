// The exported recipes data, ingredient-line formatting and icons for React
// Native, drawn with react-native-svg from the path data in the export.
//
// Copy the folder from `make export PLATFORM=react-native CATEGORY=recipes` to
// ./recipes, and AssetIcon.tsx from platforms/react-native/ next to this file.
//
// Type-checked in strict mode by `make check-platforms ONLY=react-native`
// against a real export and the react-native and react-native-svg types.
// Type-checked only: it has not been rendered in a running app.

import React from 'react';

import { AssetIcon, type IconShape } from './AssetIcon';

import recipesData from './recipes/data/recipes.json';
import icons from './recipes/icons.json';

export { recipesData };

export type Recipe = (typeof recipesData.recipes)[number];
export type RecipeLine = { ingredient: string; amount?: number; unit?: string; note?: string; optional?: boolean };

/** `<RecipesIcon name="diets/vegan" color="#2B8A3E" />`, `<RecipesIcon name="ui/timer" />` */
export function RecipesIcon({ name, size, color }: { name: string; size?: number; color?: string }) {
  return <AssetIcon shapes={(icons as Record<string, IconShape[]>)[name] ?? []} size={size} color={color} />;
}

/** 2 -> "2", 0.5 -> "½", 1.5 -> "1½", 0.3 -> "0.3". */
export function amountText(amount: number): string {
  const whole = Math.floor(amount);
  const part = Math.round((amount - whole) * 100) / 100;
  const fractions: Record<string, string> = { '0.25': '¼', '0.5': '½', '0.75': '¾' };
  const fraction = fractions[String(part)];
  if (fraction) return `${whole > 0 ? whole : ''}${fraction}`;
  return part === 0 ? String(whole) : String(amount);
}

/**
 * "400 g spaghetti", "2 onions, chopped", "½ lemon, juice only" or "salt, to taste".
 * Pass `servings` to scale the amount from the recipe's own number of servings.
 */
export function ingredientLine(recipe: Recipe, item: RecipeLine, servings: number = recipe.servings): string {
  const ingredient = recipesData.ingredients.find((i) => i.id === item.ingredient);
  if (!ingredient) return item.ingredient;
  const unit = recipesData.units.units.find((u) => u.id === item.unit);
  let text = ingredient.name;
  if (item.amount !== undefined && unit) {
    const amount = (item.amount * servings) / recipe.servings;
    const many = amount > 1;
    if (unit.kind !== 'count') text = `${amountText(amount)} ${unit.symbol} ${ingredient.plural}`; // 600 g potatoes
    else if (unit.name === '') text = `${amountText(amount)} ${many ? ingredient.plural : ingredient.name}`; // a plain count: 2 onions
    else text = `${amountText(amount)} ${many ? unit.plural : unit.name} ${ingredient.name}`;
  }
  if (item.note) text += `, ${item.note}`;
  return text + (item.optional ? ' (optional)' : '');
}
