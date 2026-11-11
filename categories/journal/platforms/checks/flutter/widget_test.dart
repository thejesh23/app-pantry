import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart'; // ignore: deprecated_member_use
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart' show rootBundle;
import 'package:flutter_test/flutter_test.dart';
import 'package:journal_check/journal_assets.dart';

void main() {
  testWidgets('loads the journal export, numbers days, picks the daily prompt, counts streaks and paints icons', (tester) async {
    final data = (await tester.runAsync(loadJournalData))!;
    final prompts = (data['prompts'] as List).cast<Map<String, dynamic>>();
    final moods = (data['moods']['moods'] as List).cast<Map<String, dynamic>>();
    expect(prompts.length, greaterThanOrEqualTo(150));
    expect((data['templates'] as List).length, greaterThanOrEqualTo(10));
    expect(moods.length, 5);

    expect([dayNumber(1970, 1, 1), dayNumber(2000, 3, 1), dayNumber(2024, 2, 29), dayNumber(2026, 11, 26), dayNumber(1969, 12, 31)], [0, 11017, 19782, 20783, -1]);
    expect([weekday(20783), weekday(0), weekday(-1), weekday(-4)], [3, 3, 2, 6]);
    // Dart's own calendar must agree, for every day of two centuries.
    final epoch = DateTime.utc(1970);
    for (var day = DateTime.utc(1900); day.year < 2100; day = day.add(const Duration(days: 1))) {
      final number = dayNumberOf(day);
      expect(number, day.difference(epoch).inDays, reason: '$day');
      expect(weekday(number), day.weekday - 1, reason: '$day');
    }

    expect([promptStep(150), promptStep(7), promptStep(1), promptStep(2)], [97, 5, 1, 3]);
    expect([promptIndex(0, 150), promptIndex(1, 150), promptIndex(20783, 150), promptIndex(-1, 150), promptIndex(5, 0)], [0, 97, 101, 53, null]);
    expect({for (var day = 0; day < prompts.length; day++) promptOn(data, day)!['id']}.length, prompts.length);
    expect([for (final day in [20454, 20783, 11017]) promptOn(data, day)!['id']], ['stress-04', 'mindfulness-12', 'gratitude-05']);

    expect([for (final today in [12, 13, 14]) currentStreak([10, 11, 12], today)], [3, 3, 0]);
    expect([currentStreak(<int>[], 5), currentStreak([12, 10, 11, 11], 12)], [0, 3]);
    expect([longestStreak([1, 2, 3, 7, 8]), longestStreak(<int>[]), longestStreak([5]), longestStreak([9, 3, 8, 7, 3])], [3, 0, 1, 3]);
    expect([averageTenths([4, 5, 3]), averageTenths([4, 4, 3]), averageTenths([1, 2]), averageTenths([])], [40, 37, 15, null]);

    final good = moods.firstWhere((m) => m['id'] == 'good');
    final awful = moods.firstWhere((m) => m['id'] == 'awful');
    expect(familiesFor(data, good).first['valence'], 'pleasant');
    expect(familiesFor(data, awful).first['valence'], 'unpleasant');
    expect(familiesFor(data, good).length, (data['emotions']['families'] as List).length);

    // Every mood, family, group and activity must have its icon in the asset bundle.
    final wanted = {
      'moods': moods,
      'families': data['emotions']['families'] as List,
      'groups': data['activities']['groups'] as List,
      'activities': data['activities']['activities'] as List,
    };
    for (final entry in wanted.entries) {
      for (final item in entry.value) {
        final bytes = await tester.runAsync(() => rootBundle.load('assets/journal/svg/icons/${entry.key}/${item['id']}.svg'));
        expect(bytes!.lengthInBytes, greaterThan(100));
      }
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
                for (final mood in moods) JournalIcon('moods', mood['id'] as String, size: 40, color: Colors.deepPurple),
                for (final family in ['joyful', 'peaceful', 'connected', 'energised', 'sad', 'anxious', 'angry', 'drained']) JournalIcon('families', family, size: 40, color: Colors.pink),
                for (final name in ['slept-well', 'walk', 'ate-well', 'friends', 'reading', 'music', 'meditation', 'rainy']) JournalIcon('activities', name, size: 40),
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
