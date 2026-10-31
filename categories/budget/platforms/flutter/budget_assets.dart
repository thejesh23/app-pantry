// Loads the exported budget data, does the money arithmetic and shows icons.
//
// Needs flutter_svg and asset_icon.dart from platforms/flutter/. Copy
// `assets/` from `make export PLATFORM=flutter CATEGORY=budget` into your
// project and paste pubspec-assets.yaml under `flutter:` in pubspec.yaml.
//
// Analysed and tested by `make check-platforms ONLY=flutter`: no analyzer
// issues, and a widget test loads a real export, checks the arithmetic and
// the category suggestions, and builds the icons. Not run on a device.

import 'dart:convert';

import 'package:flutter/services.dart' show rootBundle;

import 'asset_icon.dart';

const _base = 'assets/budget';

/// The whole category: `data['categories']`, `data['groups']['groups']`,
/// `data['budget_templates']`, `data['currencies']['currencies']`,
/// `data['frequencies']['frequencies']`, `data['recurring']['recurring']`,
/// `data['goals']['goals']`, `data['palette']['colors']` and the rest.
Future<Map<String, dynamic>> loadBudgetData() async =>
    jsonDecode(await rootBundle.loadString('$_base/data/budget.json')) as Map<String, dynamic>;

/// A budget icon tinted with the surrounding icon colour.
/// `BudgetIcon('groups', 'housing')`, `BudgetIcon('categories', 'cart')`
class BudgetIcon extends AssetIcon {
  const BudgetIcon(String group, String name, {super.key, super.size, super.color}) : super('budget', group, name);
}

// Amounts are whole numbers of a currency's smallest unit (cents, pence,
// yen). Nothing below uses floating point.

/// Splits [total] in proportion to [weights] so the parts add up to [total] exactly.
/// Each part is rounded down, then the units left over go one each to the
/// parts that lost the most by rounding. `allocate(1000, [1, 1, 1])` is `[334, 333, 333]`.
List<int> allocate(int total, List<int> weights) {
  if (total < 0) return [for (final part in allocate(-total, weights)) -part]; // a refund divides like a payment
  final whole = weights.fold<int>(0, (sum, weight) => sum + weight);
  if (whole <= 0) return List.filled(weights.length, 0);
  final parts = [for (final weight in weights) total * weight ~/ whole];
  final lost = [for (final weight in weights) total * weight % whole];
  final order = List.generate(weights.length, (index) => index)
    ..sort((a, b) => lost[a] != lost[b] ? lost[b].compareTo(lost[a]) : a.compareTo(b));
  final left = total - parts.fold<int>(0, (sum, part) => sum + part);
  for (final index in order.take(left)) {
    parts[index] += 1;
  }
  return parts;
}

/// What an amount paid [timesPerYear] times a year comes to each month,
/// rounded to the nearest unit. An average, for comparing and totalling.
int perMonth(int amount, int timesPerYear) =>
    amount < 0 ? -perMonth(-amount, timesPerYear) : (amount * timesPerYear * 2 + 12) ~/ 24;

/// 123450 with 2 decimals is "1234.50"; 500 with 0 is "500"; -5 with 2 is "-0.05".
/// Plain digits for export files. To show money to a person, use
/// `NumberFormat.simpleCurrency(name: code)` from package:intl.
String decimalText(int minor, int decimals) {
  final sign = minor < 0 ? '-' : '';
  final digits = minor.abs().toString().padLeft(decimals + 1, '0');
  if (decimals == 0) return '$sign$digits';
  final cut = digits.length - decimals;
  return '$sign${digits.substring(0, cut)}.${digits.substring(cut)}';
}

/// A template's shares of [income], one amount per allocation, adding up to [income] exactly.
List<int> templateAmounts(Map<String, dynamic> template, int income) =>
    allocate(income, [for (final item in template['allocations'] as List) item['percent'] as int]);

/// The category whose keyword appears in [text] as whole words, or null.
/// The longest keyword wins, so "student loan" beats "loan"; on a tie the
/// category listed first wins. Pass [kind] ('expense' or 'income') to look
/// only at that kind.
Map<String, dynamic>? suggestCategory(Map<String, dynamic> data, String text, {String? kind}) {
  final words = text.toLowerCase().split(RegExp(r'[^\p{L}\p{N}]+', unicode: true)).where((word) => word.isNotEmpty);
  final padded = ' ${words.join(' ')} ';
  Map<String, dynamic>? best;
  var length = 0;
  for (final category in (data['categories'] as List).cast<Map<String, dynamic>>()) {
    if (kind != null && category['kind'] != kind) continue;
    for (final keyword in (category['keywords'] as List).cast<String>()) {
      if (keyword.length > length && padded.contains(' $keyword ')) {
        best = category;
        length = keyword.length;
      }
    }
  }
  return best;
}
