// Loads the exported recipes data, formats ingredient lines and shows icons.
//
// Needs flutter_svg and asset_icon.dart from platforms/flutter/. Copy
// `assets/` from `make export PLATFORM=flutter CATEGORY=recipes` into your
// project and paste pubspec-assets.yaml under `flutter:` in pubspec.yaml.
//
// Analysed and tested by `make check-platforms ONLY=flutter`: no analyzer
// issues, and a widget test loads a real export, formats and scales
// ingredient lines and builds the icons. Not run on a device.

import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;

import 'asset_icon.dart';

const _base = 'assets/recipes';

/// The whole category: `data['recipes']`, `data['ingredients']`,
/// `data['collections']`, `data['meal_plans']`, `data['units']['units']`,
/// `data['aisles']['aisles']`, `data['diets']['diets']` and the cooking tables.
Future<Map<String, dynamic>> loadRecipesData() async =>
    jsonDecode(await rootBundle.loadString('$_base/data/recipes.json')) as Map<String, dynamic>;

/// A recipes icon tinted with the surrounding icon colour.
/// `RecipesIcon('diets', 'vegan')`, `RecipesIcon('ui', 'timer')`
class RecipesIcon extends AssetIcon {
  const RecipesIcon(String group, String name, {super.key, super.size, super.color}) : super('recipes', group, name);
}

/// 2 -> "2", 0.5 -> "½", 1.5 -> "1½", 0.3 -> "0.3".
String amountText(num amount) {
  final whole = amount.floor();
  final hundredths = ((amount - whole) * 100).round();
  const fractions = {25: '¼', 50: '½', 75: '¾'};
  if (fractions.containsKey(hundredths)) return '${whole > 0 ? whole : ''}${fractions[hundredths]}';
  if (hundredths == 0) return '$whole';
  return amount.toString();
}

/// "400 g spaghetti", "2 onions, chopped", "½ lemon, juice only" or "salt, to taste".
/// Pass [servings] to scale the amount from the recipe's own number of servings.
String ingredientLine(Map<String, dynamic> data, Map<String, dynamic> recipe, Map<String, dynamic> item, {int? servings}) {
  final ingredient = (data['ingredients'] as List).cast<Map<String, dynamic>>().firstWhere((i) => i['id'] == item['ingredient']);
  var text = ingredient['name'] as String;
  if (item['amount'] != null) {
    final unit = (data['units']['units'] as List).cast<Map<String, dynamic>>().firstWhere((u) => u['id'] == item['unit']);
    final amount = (item['amount'] as num) * (servings ?? recipe['servings'] as int) / (recipe['servings'] as int);
    final many = amount > 1;
    if (unit['kind'] != 'count') {
      text = '${amountText(amount)} ${unit['symbol']} ${ingredient['plural']}'; // 600 g potatoes
    } else if ((unit['name'] as String).isEmpty) {
      text = '${amountText(amount)} ${many ? ingredient['plural'] : ingredient['name']}'; // a plain count: 2 onions
    } else {
      text = '${amountText(amount)} ${many ? unit['plural'] : unit['name']} ${ingredient['name']}';
    }
  }
  if (item['note'] != null) text += ', ${item['note']}';
  return text + (item['optional'] == true ? ' (optional)' : '');
}
