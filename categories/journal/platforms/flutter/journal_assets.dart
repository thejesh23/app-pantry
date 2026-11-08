// Loads the exported journal data, does the date arithmetic and shows icons.
//
// Needs flutter_svg and asset_icon.dart from platforms/flutter/. Copy
// `assets/` from `make export PLATFORM=flutter CATEGORY=journal` into your
// project and paste pubspec-assets.yaml under `flutter:` in pubspec.yaml.
//
// Analysed and tested by `make check-platforms ONLY=flutter`: no analyzer
// issues, and a widget test loads a real export, checks day numbers against
// Dart's own calendar, the prompt of the day and the streaks, and builds the
// icons. Not run on a device.

import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;

import 'asset_icon.dart';

const _base = 'assets/journal';

/// The whole category: `data['prompts']`, `data['themes']['themes']`,
/// `data['templates']`, `data['moods']['moods']`, `data['emotions']`,
/// `data['activities']`, `data['scales']['scales']`, `data['streaks']`,
/// `data['messages']`, `data['support']`, `data['palette']['colors']`.
Future<Map<String, dynamic>> loadJournalData() async =>
    jsonDecode(await rootBundle.loadString('$_base/data/journal.json')) as Map<String, dynamic>;

/// A journal icon tinted with the surrounding icon colour.
/// `JournalIcon('moods', 'good')`, `JournalIcon('activities', 'walk')`
class JournalIcon extends AssetIcon {
  const JournalIcon(String group, String name, {super.key, super.size, super.color}) : super('journal', group, name);
}

// A day is a whole number: days since 1 January 1970 in the user's own
// calendar, with no time of day and no time zone.

/// Days from 1 January 1970 to a date in the Gregorian calendar. `dayNumber(2000, 3, 1)` is 11017.
int dayNumber(int year, int month, int day) {
  final y = month <= 2 ? year - 1 : year;
  final era = (y >= 0 ? y : y - 399) ~/ 400;
  final yearOfEra = y - era * 400;
  final dayOfYear = (153 * (month > 2 ? month - 3 : month + 9) + 2) ~/ 5 + day - 1;
  final dayOfEra = yearOfEra * 365 + yearOfEra ~/ 4 - yearOfEra ~/ 100 + dayOfYear;
  return era * 146097 + dayOfEra - 719468;
}

/// The day number of a [DateTime], read in whatever zone it carries.
int dayNumberOf(DateTime date) => dayNumber(date.year, date.month, date.day);

/// 0 for Monday to 6 for Sunday.
int weekday(int day) => ((day + 3) % 7 + 7) % 7;

int _gcd(int a, int b) => b == 0 ? a : _gcd(b, a % b);

/// How far to jump through a list of [count] prompts from one day to the next:
/// a little over six tenths of the list, moved up until it shares no factor
/// with [count], so every prompt comes round once before any repeats.
int promptStep(int count) {
  if (count <= 1) return 1;
  var step = count * 618 ~/ 1000 + 1;
  while (_gcd(step, count) != 1) {
    step += 1;
  }
  return step;
}

/// Which of [count] prompts to show on a day, or null when there are none.
int? promptIndex(int day, int count) {
  if (count <= 0) return null;
  final index = day.remainder(count) * promptStep(count) % count;
  return index < 0 ? index + count : index;
}

/// The prompt for a day. Every device shows the same one, with nothing stored.
Map<String, dynamic>? promptOn(Map<String, dynamic> data, int day) {
  final prompts = data['prompts'] as List;
  final index = promptIndex(day, prompts.length);
  return index == null ? null : prompts[index] as Map<String, dynamic>;
}

/// How many days in a row have an entry, counting back from [today]. A day with
/// no entry yet does not break the streak: the count then runs back from yesterday.
int currentStreak(Iterable<int> days, int today) {
  final written = days.toSet();
  final last = written.contains(today) ? today : today - 1;
  var length = 0;
  while (written.contains(last - length)) {
    length += 1;
  }
  return length;
}

/// The longest run of consecutive days with an entry.
int longestStreak(Iterable<int> days) {
  final written = days.toSet();
  var best = 0;
  for (final start in written) {
    if (written.contains(start - 1)) continue;
    var length = 1;
    while (written.contains(start + length)) {
      length += 1;
    }
    if (length > best) best = length;
  }
  return best;
}

/// The mean of whole-number scores in tenths, rounded to the nearest:
/// `[4, 4, 3]` is 37, shown as 3.7. Null when there are no scores.
int? averageTenths(List<int> scores) {
  if (scores.isEmpty) return null;
  final sum = scores.fold<int>(0, (total, score) => total + score);
  return (sum * 20 + scores.length) ~/ (2 * scores.length);
}

/// Emotion families to offer after a mood: those with the mood's valence first, then the rest.
List<Map<String, dynamic>> familiesFor(Map<String, dynamic> data, Map<String, dynamic> mood) {
  final families = (data['emotions']['families'] as List).cast<Map<String, dynamic>>();
  return [...families.where((f) => f['valence'] == mood['valence']), ...families.where((f) => f['valence'] != mood['valence'])];
}
