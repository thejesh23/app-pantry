import 'dart:io';
import 'dart:ui' as ui;

import 'package:fitness_check/fitness_assets.dart';
import 'package:flutter/material.dart'; // ignore: deprecated_member_use
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart' show rootBundle;
import 'package:flutter_svg/flutter_svg.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('loads the export and paints icons and maps', (tester) async {
    final data = (await tester.runAsync(loadFitnessData))!;
    final map = (await tester.runAsync(loadMuscleMap))!;
    final exercises = (data['exercises'] as List).cast<Map<String, dynamic>>();
    expect(exercises.length, greaterThan(100));
    final pushUp = exercises.firstWhere((e) => e['id'] == 'push-up');
    expect(pushUp['photos'], ['assets/fitness/photos/push-up-0.jpg', 'assets/fitness/photos/push-up-1.jpg']);
    expect((pushUp['translations']['hi']['instructions'] as List).isNotEmpty, true);
    expect(pushUp['animation'], 'assets/fitness/animations/push-up.webp');
    final animation = (await tester.runAsync(() => rootBundle.load(pushUp['animation'] as String)))!;
    expect(animation.lengthInBytes, greaterThan(10000));

    Widget body(String view, Set<String> active) {
      final box = (map['views'][view]['view_box'] as List).cast<num>();
      return SizedBox(
        height: 420,
        child: AspectRatio(aspectRatio: box[2] / box[3], child: CustomPaint(painter: MuscleMapPainter(map, view, active))),
      );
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
              child: Row(mainAxisSize: MainAxisSize.min, children: [
                Column(mainAxisSize: MainAxisSize.min, children: [
                  const FitnessIcon('equipment', 'dumbbell', size: 48),
                  const FitnessIcon('muscle-groups', 'chest', size: 48, color: Colors.indigo),
                  const FitnessIcon('ui', 'timer', size: 48, color: Colors.teal),
                  SvgPicture.asset('assets/fitness/svg/badges/first-workout.svg', width: 72),
                ]),
                body('front', {'chest', 'abs', 'quadriceps'}),
                body('back', {'lats', 'glutes', 'calves'}),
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
