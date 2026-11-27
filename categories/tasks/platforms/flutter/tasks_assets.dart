// Loads the exported tasks data, does the date arithmetic, reads quick-add
// text and shows icons.
//
// Needs flutter_svg and asset_icon.dart from platforms/flutter/. Copy
// `assets/` from `make export PLATFORM=flutter CATEGORY=tasks` into your
// project and paste pubspec-assets.yaml under `flutter:` in pubspec.yaml.
//
// Analysed and tested by `make check-platforms ONLY=flutter`: no analyzer
// issues, and a widget test loads a real export, checks day numbers and dates
// against Dart's own calendar, repeating tasks, due buckets, smart lists and
// quick add, and builds the icons. Not run on a device.

import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;

import 'asset_icon.dart';

const _base = 'assets/tasks';

/// The whole category: `data['templates']`, `data['priorities']['priorities']`,
/// `data['statuses']['statuses']`, `data['areas']['areas']`,
/// `data['contexts']['contexts']`, `data['list_icons']['icons']`,
/// `data['recurrences']`, `data['due_buckets']['buckets']`,
/// `data['smart_lists']['lists']`, `data['matrix']`, `data['reminders']`,
/// `data['estimates']['estimates']`, `data['focus_timers']['timers']`,
/// `data['quick_add']`, `data['methods']['methods']`, `data['messages']`,
/// `data['tips']`, `data['palette']['colors']`.
Future<Map<String, dynamic>> loadTasksData() async =>
    jsonDecode(await rootBundle.loadString('$_base/data/tasks.json')) as Map<String, dynamic>;

/// A tasks icon tinted with the surrounding icon colour.
/// `TasksIcon('priorities', 'high')`, `TasksIcon('lists', 'groceries')`
class TasksIcon extends AssetIcon {
  const TasksIcon(String group, String name, {super.key, super.size, super.color}) : super('tasks', group, name);
}

// A day is a whole number: days since 1 January 1970 in the user's own
// calendar, with no time of day and no time zone. Weekdays count from 0 for
// Monday.

/// Days from 1 January 1970 to a date in the Gregorian calendar. `dayNumber(2026, 11, 26)` is 20783.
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

/// The year, month and day of a day number. `dateOf(20783)` is 26 November 2026.
({int year, int month, int day}) dateOf(int day) {
  final shifted = day + 719468;
  final era = (shifted >= 0 ? shifted : shifted - 146096) ~/ 146097;
  final dayOfEra = shifted - era * 146097;
  final yearOfEra = (dayOfEra - dayOfEra ~/ 1460 + dayOfEra ~/ 36524 - dayOfEra ~/ 146096) ~/ 365;
  final dayOfYear = dayOfEra - (365 * yearOfEra + yearOfEra ~/ 4 - yearOfEra ~/ 100);
  final shiftedMonth = (5 * dayOfYear + 2) ~/ 153;
  final dayOfMonth = dayOfYear - (153 * shiftedMonth + 2) ~/ 5 + 1;
  final month = shiftedMonth < 10 ? shiftedMonth + 3 : shiftedMonth - 9;
  return (year: yearOfEra + era * 400 + (month <= 2 ? 1 : 0), month: month, day: dayOfMonth);
}

/// 0 for Monday to 6 for Sunday.
int weekday(int day) => ((day + 3) % 7 + 7) % 7;

int daysInMonth(int year, int month) {
  if (month == 2) return year % 4 == 0 && (year % 100 != 0 || year % 400 == 0) ? 29 : 28;
  return const [4, 6, 9, 11].contains(month) ? 30 : 31;
}

/// The same day of the month [months] later, or the month's last day if it is
/// shorter: 31 January plus one month is 28 or 29 February. [months] may be
/// negative. (`DateTime(2026, 1 + 1, 31)` rolls over into March instead.)
int addMonths(int day, int months) {
  final from = dateOf(day);
  final index = from.year * 12 + (from.month - 1) + months;
  final year = (index >= 0 ? index : index - 11) ~/ 12;
  final month = index - year * 12 + 1;
  final last = daysInMonth(year, month);
  return dayNumber(year, month, from.day < last ? from.day : last);
}

/// The first day a repeating task falls on that is later than [after].
///
/// [rule] has `unit` and `every`, and for weekly rules optionally `weekdays`,
/// as in `data['recurrences']['recurrences']`. [start] is the task's first due
/// date. Every date is worked out from [start], never from the previous date,
/// so a task that starts on the 31st returns to the 31st after a shorter
/// month. With weekdays, the task falls on those days of every `every`th
/// week, counting weeks from the Monday of the week [start] is in.
int nextOccurrence(Map<String, dynamic> rule, int start, int after) {
  final unit = rule['unit'] as String;
  final every = rule['every'] as int;
  final weekdays = (rule['weekdays'] as List?)?.cast<int>() ?? const <int>[];
  if (weekdays.isNotEmpty) {
    final firstWeek = start - weekday(start);
    var day = after + 1 > start ? after + 1 : start;
    while (!weekdays.contains(weekday(day)) || (day - weekday(day) - firstWeek) ~/ 7 % every != 0) {
      day += 1;
    }
    return day;
  }
  if (after < start) return start;
  if (unit == 'day' || unit == 'week') {
    final step = every * (unit == 'week' ? 7 : 1);
    return start + ((after - start) ~/ step + 1) * step;
  }
  final months = every * (unit == 'year' ? 12 : 1);
  final from = dateOf(start);
  final to = dateOf(after);
  final count = ((to.year * 12 + to.month) - (from.year * 12 + from.month)) ~/ months;
  final candidate = addMonths(start, count * months);
  return candidate > after ? candidate : addMonths(start, (count + 1) * months);
}

/// The id of the due bucket a task belongs to. [due] is a day number, or null for no date.
String? dueBucket(Map<String, dynamic> data, int? due, int today) {
  for (final bucket in (data['due_buckets']['buckets'] as List).cast<Map<String, dynamic>>()) {
    final dated = bucket['dated'] as bool;
    if (due == null) {
      if (!dated) return bucket['id'] as String;
    } else if (dated && ((bucket['from'] as int?) ?? due - today) <= due - today && due - today <= ((bucket['to'] as int?) ?? due - today)) {
      return bucket['id'] as String;
    }
  }
  return null;
}

/// Progress as a whole percentage, rounded down: 100 only when everything is
/// done, and at least 1 as soon as anything is.
int percentDone(int done, int total) {
  if (total <= 0 || done <= 0) return 0;
  final percent = (done < total ? done : total) * 100 ~/ total;
  return percent < 1 ? 1 : percent;
}

/// How long [sessions] focus sessions take, with a break after each one except the last.
int focusMinutes(Map<String, dynamic> timer, int sessions) {
  var total = 0;
  for (var session = 1; session <= sessions; session++) {
    total += timer['work_minutes'] as int;
    if (session < sessions) {
      total += (session % (timer['sessions_before_long_break'] as int) == 0 ? timer['long_break_minutes'] : timer['break_minutes']) as int;
    }
  }
  return total;
}

/// The id of the quadrant of the urgent-important matrix a task falls in. [priority] is a priority id.
String? quadrant(Map<String, dynamic> data, int? due, int today, String priority) {
  final matrix = data['matrix'] as Map<String, dynamic>;
  final ranks = {for (final item in data['priorities']['priorities'] as List) item['id'] as String: item['rank'] as int};
  final urgent = due != null && due - today <= (matrix['urgent_within_days'] as int);
  final important = (ranks[priority] ?? 0) >= (ranks[matrix['important_from']] ?? 0);
  for (final item in matrix['quadrants'] as List) {
    if (item['urgent'] == urgent && item['important'] == important) return item['id'] as String;
  }
  return null;
}

/// Whether a task belongs to a smart list from `data['smart_lists']['lists']`.
bool inSmartList(Map<String, dynamic> data, Map<String, dynamic> list,
    {required bool done, required int? due, required int today, required String priority, required bool inList}) {
  final filter = list['filter'] as Map<String, dynamic>;
  if (filter['done'] != done) return false;
  final buckets = filter['buckets'] as List?;
  if (buckets != null && !buckets.contains(dueBucket(data, due, today))) return false;
  final priorities = filter['priorities'] as List?;
  if (priorities != null && !priorities.contains(priority)) return false;
  return filter['in_list'] == null || filter['in_list'] == inList;
}

/// What quick add read from a task's text. [due] is a day number and
/// [priority] a priority id; each is null when the text does not give one.
class QuickAddResult {
  const QuickAddResult(this.title, {this.due, this.priority, this.tags = const []});

  final String title;
  final int? due;
  final String? priority;
  final List<String> tags;

  @override
  String toString() => 'QuickAddResult($title, due: $due, priority: $priority, tags: $tags)';
}

/// Lowercases A to Z only, so every platform agrees on the result.
String lowerAscii(String text) => String.fromCharCodes(text.codeUnits.map((unit) => unit >= 65 && unit <= 90 ? unit + 32 : unit));

final _tagName = RegExp(r'^[a-z0-9_-]+$');
final _spaces = RegExp(r'[ \t\n\r]+');

/// Reads a due date, a priority and tags off the end of a task as it is
/// typed: "Pay rent by friday !high #home".
///
/// Only the end of the text is read: words are taken off the end for as long
/// as the last one is a tag, a priority marker or a date, and a joiner such
/// as "by" is dropped when it comes just before a date. A weekday means the
/// next one after today. If nothing would be left, nothing is read and the
/// whole text is the title.
QuickAddResult readQuickAdd(Map<String, dynamic> data, String text, int today) {
  final rules = data['quick_add'] as Map<String, dynamic>;
  final words = text.split(_spaces).where((word) => word.isNotEmpty).toList();
  final dates = {for (final item in rules['dates'] as List) item['phrase'] as String: item as Map<String, dynamic>};
  final markers = {for (final item in rules['priorities'] as List) item['marker'] as String: item['priority'] as String};
  final prefix = rules['tag_prefix'] as String;
  final joiners = rules['joiners'] as List;
  var kept = words.length;
  int? due;
  String? priority;
  final tags = <String>[];
  while (kept > 0) {
    final last = lowerAscii(words[kept - 1]);
    final pair = kept > 1 ? '${lowerAscii(words[kept - 2])} $last' : '';
    final found = dates[pair] ?? dates[last];
    if (last.startsWith(prefix) && _tagName.hasMatch(last.substring(prefix.length))) {
      final tag = last.substring(prefix.length);
      if (!tags.contains(tag)) tags.insert(0, tag);
      kept -= 1;
    } else if (markers.containsKey(last) && priority == null) {
      priority = markers[last];
      kept -= 1;
    } else if (due == null && found != null) {
      kept -= dates.containsKey(pair) ? 2 : 1;
      final days = found['days'] as int?;
      due = days != null ? today + days : today + ((found['weekday'] as int) - weekday(today) + 6) % 7 + 1;
      if (kept > 0 && joiners.contains(lowerAscii(words[kept - 1]))) kept -= 1;
    } else {
      break;
    }
  }
  if (kept == 0) return QuickAddResult(words.join(' '));
  return QuickAddResult(words.take(kept).join(' '), due: due, priority: priority, tags: tags);
}

/// The day each item of a project template falls on, given the day of its anchor.
List<({String text, int day})> schedule(Map<String, dynamic> template, int anchor) => [
      for (final item in template['items'] as List)
        if (item['offset'] != null) (text: item['text'] as String, day: anchor + (item['offset'] as int)),
    ];
