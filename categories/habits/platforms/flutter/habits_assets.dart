// Loads the exported habits data and shows its icons.
//
// Needs flutter_svg and asset_icon.dart from platforms/flutter/. Copy
// `assets/` from `make export PLATFORM=flutter CATEGORY=habits` into your
// project and paste pubspec-assets.yaml under `flutter:` in pubspec.yaml.
//
// Analysed and tested by `make check-platforms ONLY=flutter`: no analyzer
// issues, and a widget test loads a real export and builds the icons. Not run
// on a device.

import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;
import 'package:flutter/widgets.dart';

import 'asset_icon.dart';

const _base = 'assets/habits';

/// The whole category: `data['habits']`, `data['routines']`,
/// `data['challenges']`, `data['areas']['areas']`, `data['units']['units']`,
/// `data['palette']['colors']`, `data['streaks']` and `data['messages']`.
Future<Map<String, dynamic>> loadHabitsData() async =>
    jsonDecode(await rootBundle.loadString('$_base/data/habits.json')) as Map<String, dynamic>;

/// A habits icon tinted with the surrounding icon colour.
/// `HabitsIcon('habits', 'water')`, `HabitsIcon('areas', 'sleep')`
class HabitsIcon extends AssetIcon {
  const HabitsIcon(String group, String name, {super.key, super.size, super.color}) : super('habits', group, name);
}

/// "8 glasses", "10 minutes", "At most 2 cups" or "Done or not".
String targetText(Map<String, dynamic> data, Map<String, dynamic> habit, {int? target}) {
  final value = target ?? (habit['target'] as int? ?? 0);
  final String amount;
  switch (habit['tracking'] as String) {
    case 'duration':
      amount = '$value minute${value == 1 ? '' : 's'}';
    case 'count':
      final unit = (data['units']['units'] as List).cast<Map<String, dynamic>>().firstWhere((u) => u['id'] == habit['unit']);
      amount = '${_grouped(value)} ${value == 1 ? unit['name'] : unit['plural']}';
    default:
      return 'Done or not';
  }
  return habit['kind'] == 'quit' ? 'At most $amount' : amount;
}

/// The colour an area's habits are tinted with, for a light or dark background.
Color areaColor(Map<String, dynamic> data, String areaId, Brightness brightness) {
  final area = (data['areas']['areas'] as List).firstWhere((a) => a['id'] == areaId);
  final entry = (data['palette']['colors'] as List).firstWhere((c) => c['id'] == area['color']);
  final hex = entry[brightness == Brightness.dark ? 'dark' : 'light'] as String;
  return Color(0xFF000000 | int.parse(hex.substring(1), radix: 16));
}

String _grouped(int value) => value.toString().replaceAllMapped(RegExp(r'(\d)(?=(\d{3})+$)'), (m) => '${m[1]},');
