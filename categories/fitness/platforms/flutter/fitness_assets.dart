// Loads the exported fitness data and draws icons and the muscle map.
//
// Needs flutter_svg (icons, illustrations, badges), path_drawing (the muscle
// map) and asset_icon.dart from platforms/flutter/. Copy `assets/` from
// `make export PLATFORM=flutter CATEGORY=fitness` into your project and paste
// pubspec-assets.yaml under `flutter:` in pubspec.yaml.
//
// Analysed and tested by `make check-platforms ONLY=flutter`: no analyzer
// issues, and a widget test loads a real export and paints the icons and both
// muscle maps. Not run on a device.

import 'dart:convert';
import 'dart:math' as math;

import 'package:flutter/widgets.dart';
import 'package:flutter/services.dart' show rootBundle;
import 'package:path_drawing/path_drawing.dart';

import 'asset_icon.dart';

const _base = 'assets/fitness';

/// The whole category: `data['exercises']`, `data['workouts']`,
/// `data['muscles']['muscles']`, `data['equipment']['equipment']` and more.
Future<Map<String, dynamic>> loadFitnessData() async =>
    jsonDecode(await rootBundle.loadString('$_base/data/fitness.json')) as Map<String, dynamic>;

Future<Map<String, dynamic>> loadMuscleMap() async =>
    jsonDecode(await rootBundle.loadString('$_base/data/muscle-map.json')) as Map<String, dynamic>;

/// A fitness icon tinted with the surrounding icon colour.
/// `FitnessIcon('equipment', 'dumbbell')`
class FitnessIcon extends AssetIcon {
  const FitnessIcon(String group, String name, {super.key, super.size, super.color}) : super('fitness', group, name);
}

/// `CustomPaint(painter: MuscleMapPainter(map, 'front', {'chest', 'abs'}))`
/// inside an `AspectRatio` built from the view's `view_box`.
class MuscleMapPainter extends CustomPainter {
  MuscleMapPainter(this.map, this.view, this.active);

  final Map<String, dynamic> map;
  final String view;
  final Set<String> active;

  static Color _hex(String value) => Color(0xFF000000 | int.parse(value.substring(1), radix: 16));

  @override
  void paint(Canvas canvas, Size size) {
    final colors = map['colors'] as Map<String, dynamic>;
    final body = map['views'][view] as Map<String, dynamic>;
    final box = (body['view_box'] as List).map((n) => (n as num).toDouble()).toList();
    final scale = math.min(size.width / box[2], size.height / box[3]);
    canvas.scale(scale);
    canvas.translate(-box[0], -box[1]);

    final outline = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = (map['outline_width'] as num).toDouble()
      ..strokeJoin = StrokeJoin.round
      ..color = _hex(colors['outline'] as String);

    for (final shape in body['shapes'] as List) {
      final path = parseSvgPathData(shape['d'] as String);
      final role = shape['role'] as String;
      if (role == 'limb') {
        canvas.drawPath(
          path,
          Paint()
            ..style = PaintingStyle.stroke
            ..strokeCap = StrokeCap.round
            ..strokeWidth = ((shape['stroke_width'] ?? 1) as num).toDouble()
            ..color = _hex(colors['base'] as String),
        );
      } else if (role == 'muscle' || role == 'region') {
        final isActive = role == 'muscle' && active.contains(shape['id']);
        canvas.drawPath(path, Paint()..color = _hex(colors[isActive ? 'active' : 'muscle'] as String));
        canvas.drawPath(path, outline);
      } else {
        canvas.drawPath(path, Paint()..color = _hex((colors[role] ?? colors['base']) as String));
      }
    }
  }

  @override
  bool shouldRepaint(MuscleMapPainter old) => old.view != view || old.active != active || old.map != map;
}
