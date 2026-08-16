// Uses the helpers the way hybrid.md shows, so the guide's snippet is analysed too.
import 'package:flutter/material.dart'; // ignore: deprecated_member_use
import 'package:flutter_svg/flutter_svg.dart';

import 'fitness_assets.dart';

void main() => runApp(const MaterialApp(home: Demo()));

class Demo extends StatelessWidget {
  const Demo({super.key});

  Future<(Map<String, dynamic>, Map<String, dynamic>)> _load() async => (await loadFitnessData(), await loadMuscleMap());

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: FutureBuilder(
        future: _load(),
        builder: (context, snapshot) {
          if (!snapshot.hasData) return const SizedBox();
          final (data, map) = snapshot.data!;
          final exercises = (data['exercises'] as List).cast<Map<String, dynamic>>();
          final box = (map['views']['front']['view_box'] as List).cast<num>();
          return Column(
            children: [
              Text('${exercises.length} exercises'),
              const FitnessIcon('equipment', 'dumbbell'),
              SvgPicture.asset('assets/fitness/svg/badges/first-workout.svg'),
              AspectRatio(
                aspectRatio: box[2] / box[3],
                child: CustomPaint(painter: MuscleMapPainter(map, 'front', {'chest', 'triceps'})),
              ),
            ],
          );
        },
      ),
    );
  }
}
