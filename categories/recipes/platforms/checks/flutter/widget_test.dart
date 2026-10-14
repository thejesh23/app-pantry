import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart'; // ignore: deprecated_member_use
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart' show rootBundle;
import 'package:flutter_test/flutter_test.dart';
import 'package:recipes_check/recipes_assets.dart';

void main() {
  testWidgets('loads the recipes export, formats and scales lines and paints icons', (tester) async {
    final data = (await tester.runAsync(loadRecipesData))!;
    final recipes = (data['recipes'] as List).cast<Map<String, dynamic>>();
    Map<String, dynamic> recipe(String id) => recipes.firstWhere((r) => r['id'] == id);
    List<String> lines(Map<String, dynamic> r, {int? servings}) =>
        (r['ingredients'] as List).cast<Map<String, dynamic>>().map((i) => ingredientLine(data, r, i, servings: servings)).toList();
    expect(recipes.length, greaterThanOrEqualTo(40));
    expect((data['meal_plans'] as List).length, greaterThanOrEqualTo(2));

    final pasta = recipe('tomato-basil-pasta');
    expect(lines(pasta), containsAll(['400 g spaghetti', '3 cloves garlic, thinly sliced', '2 tins chopped tomatoes', '40 g parmesan, finely grated (optional)', 'salt, to taste']));
    expect(lines(pasta, servings: 2), containsAll(['200 g spaghetti', '1 tin chopped tomatoes', '1½ cloves garlic, thinly sliced']));
    expect(lines(recipe('chickpea-salad')), contains('½ cucumber, diced'));
    expect(lines(recipe('chicken-tray-bake')), contains('600 g potatoes, in chunks'));
    expect([2, 0.25, 1.5, 0.3].map(amountText).toList(), ['2', '¼', '1½', '0.3']);
    expect(pasta['allergens'], ['gluten', 'milk']);

    // Every diet and course a recipe names must have its icon in the asset bundle.
    for (final item in recipes) {
      for (final diet in item['diets'] as List) {
        final bytes = await tester.runAsync(() => rootBundle.load('assets/recipes/svg/icons/diets/$diet.svg'));
        expect(bytes!.lengthInBytes, greaterThan(100));
      }
      final bytes = await tester.runAsync(() => rootBundle.load('assets/recipes/svg/icons/courses/${item['course']}.svg'));
      expect(bytes!.lengthInBytes, greaterThan(100));
    }

    final key = GlobalKey();
    await tester.pumpWidget(MaterialApp(
      home: Scaffold(
        body: Center(
          child: RepaintBoundary(
            key: key,
            child: Container(
              color: Colors.white,
              padding: const EdgeInsets.all(16),
              child: Wrap(spacing: 12, runSpacing: 12, children: [
                for (final diet in ['vegetarian', 'vegan', 'pescatarian', 'gluten-free', 'dairy-free', 'egg-free', 'nut-free']) RecipesIcon('diets', diet, size: 40, color: Colors.green),
                for (final course in ['breakfast', 'main', 'soup', 'salad', 'dessert']) RecipesIcon('courses', course, size: 40, color: Colors.deepOrange),
                for (final aisle in ['produce', 'bakery', 'dairy-eggs', 'meat-poultry', 'fish-seafood']) RecipesIcon('aisles', aisle, size: 40),
              ]),
            ),
          ),
        ),
      ),
    ));
    await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 500)));
    await tester.pumpAndSettle();
    expect(tester.takeException(), isNull);

    final boundary = key.currentContext!.findRenderObject()! as RenderRepaintBoundary;
    final bytes = await tester.runAsync(() async {
      final image = await boundary.toImage(pixelRatio: 2);
      return (await image.toByteData(format: ui.ImageByteFormat.png))!.buffer.asUint8List();
    });
    File('render.png').writeAsBytesSync(bytes!);
  });
}
