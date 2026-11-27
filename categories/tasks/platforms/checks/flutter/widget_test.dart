import 'dart:io';
import 'dart:ui' as ui;

import 'package:flutter/material.dart'; // ignore: deprecated_member_use
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart' show rootBundle;
import 'package:flutter_test/flutter_test.dart';
import 'package:tasks_check/tasks_assets.dart';

void main() {
  testWidgets('loads the tasks export, numbers days, repeats tasks, sorts them, reads quick add and paints icons', (tester) async {
    final data = (await tester.runAsync(loadTasksData))!;
    final templates = (data['templates'] as List).cast<Map<String, dynamic>>();
    final priorities = (data['priorities']['priorities'] as List).cast<Map<String, dynamic>>();
    expect(templates.length, greaterThanOrEqualTo(30));
    expect(priorities.length, 4);
    expect((data['list_icons']['icons'] as List).length, greaterThanOrEqualTo(36));

    const today = 20783; // Thursday 26 November 2026
    List<int> ymd(int day) => [dateOf(day).year, dateOf(day).month, dateOf(day).day];
    expect([dayNumber(2026, 11, 26), weekday(today)], [today, 3]);
    expect([for (final day in [0, 20783, 19782, -1, 11017]) ymd(day)], [[1970, 1, 1], [2026, 11, 26], [2024, 2, 29], [1969, 12, 31], [2000, 3, 1]]);
    // Dart's own calendar must agree, for every day of two centuries.
    final epoch = DateTime.utc(1970);
    for (var day = DateTime.utc(1900); day.year < 2100; day = day.add(const Duration(days: 1))) {
      final number = day.difference(epoch).inDays;
      expect(dayNumberOf(day), number, reason: '$day');
      expect(ymd(number), [day.year, day.month, day.day], reason: '$day');
      expect(weekday(number), day.weekday - 1, reason: '$day');
    }

    expect([daysInMonth(2024, 2), daysInMonth(2023, 2), daysInMonth(1900, 2), daysInMonth(2000, 2), daysInMonth(2026, 11)], [29, 28, 28, 29, 30]);
    expect([addMonths(20484, 1), addMonths(20484, 2), addMonths(19782, 12), addMonths(19782, 48), addMonths(20543, -1), addMonths(20484, -13)], [20512, 20543, 20147, 21243, 20512, 20088]);

    Map<String, dynamic> rule(String unit, int every, [List<int>? weekdays]) => {'unit': unit, 'every': every, 'weekdays': ?weekdays};
    final monthly = rule('month', 1), yearly = rule('year', 1);
    final weekdays = rule('week', 1, [0, 1, 2, 3, 4]), twoDays = rule('week', 2, [0, 2]);
    expect([for (final after in [20484, 20512, 20542, 20474]) nextOccurrence(monthly, 20484, after)], [20512, 20543, 20543, 20484]);
    expect([nextOccurrence(yearly, 19782, 19782), nextOccurrence(yearly, 19782, dayNumber(2027, 12, 31))], [20147, 21243]);
    expect([for (final after in [99, 100, 104]) nextOccurrence(rule('day', 3), 100, after)], [100, 103, 106]);
    expect(nextOccurrence(rule('week', 2), today, today), 20797);
    expect([nextOccurrence(weekdays, today, 20783), nextOccurrence(weekdays, today, 20784)], [20784, 20787]);
    expect([for (final after in [20782, 20794, 20796]) nextOccurrence(twoDays, today, after)], [20794, 20796, 20808]);
    final presets = {for (final item in data['recurrences']['recurrences'] as List) item['id'] as String: item['rule'] as Map<String, dynamic>};
    expect([nextOccurrence(presets['weekends']!, today, today), nextOccurrence(presets['quarterly']!, 20484, 20484)], [20785, dayNumber(2026, 4, 30)]);

    expect([for (final due in [20700, 20782, 20783, 20784, 20785, 20790, 20791, null]) dueBucket(data, due, today)],
        ['overdue', 'overdue', 'today', 'tomorrow', 'next-7-days', 'next-7-days', 'later', 'no-date']);
    expect([percentDone(0, 0), percentDone(0, 5), percentDone(5, 5), percentDone(1, 3), percentDone(2, 3), percentDone(199, 200), percentDone(1, 200), percentDone(7, 5)], [0, 0, 100, 33, 66, 99, 1, 100]);
    final timers = {for (final item in data['focus_timers']['timers'] as List) item['id'] as String: item as Map<String, dynamic>};
    expect([for (final count in [0, 1, 4, 8]) focusMinutes(timers['classic']!, count)] + [focusMinutes(timers['deep']!, 3)], [0, 25, 115, 245, 320]);

    expect([
      quadrant(data, 20783, today, 'high'),
      quadrant(data, 20790, today, 'medium'),
      quadrant(data, 20785, today, 'low'),
      quadrant(data, null, today, 'none'),
      quadrant(data, 20700, today, 'none'),
      quadrant(data, null, today, 'high'),
    ], ['do-first', 'schedule', 'delegate', 'drop', 'delegate', 'schedule']);
    final smart = (data['smart_lists']['lists'] as List).cast<Map<String, dynamic>>();
    List<String> lists(bool done, int? due, String priority, bool inList) =>
        [for (final list in smart) if (inSmartList(data, list, done: done, due: due, today: today, priority: priority, inList: inList)) list['id'] as String];
    expect(lists(false, today, 'high', false), ['inbox', 'today', 'important', 'all']);
    expect(lists(false, null, 'none', true), ['someday', 'all']);
    expect(lists(true, 20700, 'high', true), ['completed']);

    List<Object?> read(String text) {
      final result = readQuickAdd(data, text, today);
      return [result.title, result.due, result.priority, result.tags];
    }

    expect(read('Buy milk tomorrow !high #errands'), ['Buy milk', 20784, 'high', ['errands']]);
    expect(read('Call mum on Sunday'), ['Call mum', 20786, null, <String>[]]);
    expect(read('Sunday league signup'), ['Sunday league signup', null, null, <String>[]]);
    expect(read('Pay rent by next week #home #money'), ['Pay rent', 20790, null, ['home', 'money']]);
    expect(read('tomorrow'), ['tomorrow', null, null, <String>[]]);
    expect(read('Report due Thursday !!'), ['Report', 20790, 'medium', <String>[]]);
    expect(read('  Water   plants\ttoday '), ['Water plants', 20783, null, <String>[]]);
    expect(read('Email #Work Sam'), ['Email #Work Sam', null, null, <String>[]]);
    expect(read('Read #a #A'), ['Read', null, null, ['a']]);
    expect(read('Fix bug !high !low'), ['Fix bug !high', null, 'low', <String>[]]);
    expect(read('Line one\r\nfriday'), ['Line one', 20784, null, <String>[]]);
    expect(read(''), ['', null, null, <String>[]]);

    final moving = templates.firstWhere((template) => template['id'] == 'moving-house');
    final plan = schedule(moving, today);
    expect([plan.length, plan.first.day, plan.last.day], [(moving['items'] as List).length, today - 56, today + 14]);

    // Every priority, status, area, context, list icon and smart list must have its icon in the asset bundle.
    final wanted = {
      'priorities': priorities,
      'statuses': data['statuses']['statuses'] as List,
      'areas': data['areas']['areas'] as List,
      'contexts': data['contexts']['contexts'] as List,
      'lists': data['list_icons']['icons'] as List,
      'smart-lists': smart,
    };
    for (final entry in wanted.entries) {
      for (final item in entry.value) {
        final bytes = await tester.runAsync(() => rootBundle.load('assets/tasks/svg/icons/${entry.key}/${item['id']}.svg'));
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
                for (final priority in priorities) TasksIcon('priorities', priority['id'] as String, size: 40, color: Colors.red),
                for (final list in smart) TasksIcon('smart-lists', list['id'] as String, size: 40, color: Colors.teal),
                for (final name in ['list', 'groceries', 'travel', 'pets', 'study', 'ideas', 'packing', 'party']) TasksIcon('lists', name, size: 40),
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
