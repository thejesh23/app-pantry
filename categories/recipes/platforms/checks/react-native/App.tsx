// Uses the recipes components the way the hybrid guide shows, so the pattern is type-checked.
import React from 'react';
import { Text, View } from 'react-native';
import { ingredientLine, recipesData, RecipesIcon, type Recipe } from './RecipesAssets';

const pasta: Recipe = recipesData.recipes.find((recipe) => recipe.id === 'tomato-basil-pasta')!;
// Optional fields must be typed as optional, not missing.
export const storage: string | undefined = pasta.storage;
export const timer: number | undefined = pasta.steps[0].timer_minutes;

export default function App() {
  return (
    <View>
      <RecipesIcon name="ui/timer" />
      <Text>
        {pasta.name}: {pasta.prep_minutes + pasta.cook_minutes} min
      </Text>
      {pasta.diets.map((diet) => (
        <RecipesIcon key={diet} name={`diets/${diet}`} color="#2B8A3E" />
      ))}
      {pasta.ingredients.map((item, index) => (
        <Text key={index}>{ingredientLine(pasta, item, 2)}</Text>
      ))}
    </View>
  );
}
