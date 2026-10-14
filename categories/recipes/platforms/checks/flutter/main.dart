// Uses the recipes helpers the way the hybrid guide shows, so the pattern is analysed.
import 'package:flutter/material.dart'; // ignore: deprecated_member_use
import 'package:flutter_svg/flutter_svg.dart';

import 'recipes_assets.dart';

void main() => runApp(const MaterialApp(home: Demo()));

class Demo extends StatelessWidget {
  const Demo({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: FutureBuilder(
        future: loadRecipesData(),
        builder: (context, snapshot) {
          if (!snapshot.hasData) return const SizedBox();
          final data = snapshot.data!;
          final recipe = (data['recipes'] as List).cast<Map<String, dynamic>>().firstWhere((r) => r['id'] == 'tomato-basil-pasta');
          return ListView(
            children: [
              SvgPicture.asset('assets/recipes/svg/illustrations/empty-cookbook.svg'),
              ListTile(leading: const RecipesIcon('ui', 'timer'), title: Text(recipe['name'] as String)),
              Row(children: [for (final diet in recipe['diets'] as List) RecipesIcon('diets', diet as String)]),
              for (final item in (recipe['ingredients'] as List).cast<Map<String, dynamic>>()) Text(ingredientLine(data, recipe, item, servings: 2)),
            ],
          );
        },
      ),
    );
  }
}
