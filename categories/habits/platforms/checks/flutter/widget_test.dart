import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart'; // ignore: deprecated_member_use
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart' show rootBundle;
import 'package:flutter_test/flutter_test.dart';
import 'package:habits_check/habits_assets.dart';

void main() {
  testWidgets('loads the habits export, describes targets and paints icons', (tester) async {
    final data = (await tester.runAsync(loadHabitsData))!;
    final habits = (data['habits'] as List).cast<Map<String, dynamic>>();
    Map<String, dynamic> habit(String id) => habits.firstWhere((h) => h['id'] == id);
    expect(habits.length, greaterThanOrEqualTo(80));
    expect((data['routines'] as List).length, greaterThanOrEqualTo(10));

    final texts = ['drink-water', 'limit-coffee', 'meditate', 'step-goal', 'journal'].map((id) => targetText(data, habit(id))).toList();
    expect(texts, ['8 glasses', 'At most 2 cups', '10 minutes', '8,000 steps', 'Done or not']);
    expect(areaColor(data, 'nutrition', Brightness.light), const Color(0xFF2B8A3E));
    expect(areaColor(data, 'nutrition', Brightness.dark), const Color(0xFF69DB7C));

    // Every habit's icon must be in the asset bundle.
    for (final item in habits) {
      final bytes = await tester.runAsync(() => rootBundle.load('assets/habits/svg/icons/habits/${item['icon']}.svg'));
      expect(bytes!.lengthInBytes, greaterThan(100), reason: 'icon for ${item['id']}');
    }

    final key = GlobalKey();
    final shown = habits.where((h) => h['area'] == 'nutrition' || h['area'] == 'sleep').toList();
    await tester.pumpWidget(MaterialApp(
      home: Scaffold(
        body: Center(
          child: RepaintBoundary(
            key: key,
            child: Container(
              color: Colors.white,
              padding: const EdgeInsets.all(16),
              child: Wrap(spacing: 12, runSpacing: 12, children: [
                for (final item in shown) HabitsIcon('habits', item['icon'] as String, size: 40, color: areaColor(data, item['area'] as String, Brightness.light)),
                const HabitsIcon('areas', 'mindfulness', size: 40),
                const HabitsIcon('ui', 'streak', size: 40, color: Colors.deepOrange),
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
