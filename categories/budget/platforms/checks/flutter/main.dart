// Uses the budget helpers the way the hybrid guide shows, so the pattern is analysed.
import 'package:flutter/material.dart'; // ignore: deprecated_member_use
import 'package:flutter_svg/flutter_svg.dart';

import 'budget_assets.dart';

void main() => runApp(const MaterialApp(home: Demo()));

class Demo extends StatelessWidget {
  const Demo({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: FutureBuilder(
        future: loadBudgetData(),
        builder: (context, snapshot) {
          if (!snapshot.hasData) return const SizedBox();
          final data = snapshot.data!;
          final template = (data['budget_templates'] as List).cast<Map<String, dynamic>>().firstWhere((t) => t['id'] == 'balanced');
          final allocations = (template['allocations'] as List).cast<Map<String, dynamic>>();
          final amounts = templateAmounts(template, 300000);
          final suggestion = suggestCategory(data, 'Coffee with Sam');
          return ListView(
            children: [
              SvgPicture.asset('assets/budget/svg/illustrations/empty-budget.svg'),
              ListTile(leading: const BudgetIcon('ui', 'budget'), title: Text(template['name'] as String)),
              for (var i = 0; i < allocations.length; i++)
                ListTile(leading: BudgetIcon('groups', allocations[i]['group'] as String), title: Text(decimalText(amounts[i], 2))),
              Text(suggestion == null ? 'No suggestion' : suggestion['name'] as String),
            ],
          );
        },
      ),
    );
  }
}
