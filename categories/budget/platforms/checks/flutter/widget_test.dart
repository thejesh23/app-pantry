import 'dart:io';
import 'dart:ui' as ui;

import 'package:budget_check/budget_assets.dart';
import 'package:flutter/material.dart'; // ignore: deprecated_member_use
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart' show rootBundle;
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('loads the budget export, divides money exactly, suggests categories and paints icons', (tester) async {
    final data = (await tester.runAsync(loadBudgetData))!;
    final categories = (data['categories'] as List).cast<Map<String, dynamic>>();
    final groups = {for (final group in (data['groups']['groups'] as List).cast<Map<String, dynamic>>()) group['id'] as String: group};
    final templates = (data['budget_templates'] as List).cast<Map<String, dynamic>>();
    expect(categories.length, greaterThanOrEqualTo(80));
    expect(groups.length, 20);
    expect(templates.length, greaterThanOrEqualTo(7));

    expect(allocate(100000, [50, 30, 20]), [50000, 30000, 20000]);
    expect(allocate(1000, [1, 1, 1]), [334, 333, 333]);
    expect(allocate(250001, [50, 30, 20]), [125001, 75000, 50000]);
    expect(allocate(-1000, [1, 1, 1]), [-334, -333, -333]);
    expect(perMonth(-100, 26), -217);
    expect(allocate(0, [1, 2]), [0, 0]);
    expect(allocate(5, [0, 0]), [0, 0]);
    expect([perMonth(5000, 52), perMonth(120000, 1), perMonth(100, 26)], [21667, 10000, 217]);
    expect([decimalText(123450, 2), decimalText(500, 0), decimalText(1234, 3), decimalText(-5, 2)], ['1234.50', '500', '1.234', '-0.05']);

    final texts = ['Electricity bill March', 'Coffee with Sam', 'Student loan repayment', 'Parking ticket', 'PARKING - city centre', 'xyz'];
    expect([for (final text in texts) suggestCategory(data, text)?['id']], ['electricity', 'coffee', 'student-loan', 'fines', 'parking-tolls', null]);
    expect(suggestCategory(data, 'Birthday money from gran', kind: 'income')?['id'], 'gifts-received');
    expect(suggestCategory(data, 'gift', kind: 'income'), isNull);

    // A template divides any income exactly, and its stored split matches its allocations.
    final balanced = templates.firstWhere((t) => t['id'] == 'balanced');
    expect(templateAmounts(balanced, 300000).first, 75000);
    for (final template in templates) {
      final allocations = (template['allocations'] as List).cast<Map<String, dynamic>>();
      expect(allocations.fold<int>(0, (sum, item) => sum + (item['percent'] as int)), 100, reason: template['id'] as String);
      expect(templateAmounts(template, 123457).fold<int>(0, (sum, part) => sum + part), 123457, reason: template['id'] as String);
      for (final share in (template['split'] as List).cast<Map<String, dynamic>>()) {
        final total = allocations.where((item) => groups[item['group']]!['bucket'] == share['bucket']).fold<int>(0, (sum, item) => sum + (item['percent'] as int));
        expect(total, share['percent'], reason: template['id'] as String);
      }
    }

    // Every category's group must exist, and its icon and its group's icon must be in the asset bundle.
    for (final item in categories) {
      expect(groups[item['group']]?['kind'], item['kind'], reason: item['id'] as String);
      final bytes = await tester.runAsync(() => rootBundle.load('assets/budget/svg/icons/categories/${item['icon']}.svg'));
      expect(bytes!.lengthInBytes, greaterThan(100));
    }
    for (final group in groups.keys) {
      final bytes = await tester.runAsync(() => rootBundle.load('assets/budget/svg/icons/groups/$group.svg'));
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
                for (final group in ['housing', 'utilities', 'groceries', 'transport', 'health', 'insurance', 'savings', 'debt']) BudgetIcon('groups', group, size: 40, color: Colors.teal),
                for (final name in ['key', 'cart', 'bus', 'pill', 'ticket', 'plane', 'gift', 'bank']) BudgetIcon('categories', name, size: 40, color: Colors.indigo),
                for (final name in ['add', 'income', 'expense', 'budget', 'report', 'recurring']) BudgetIcon('ui', name, size: 40),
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
