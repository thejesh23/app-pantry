// Uses the habits helpers the way the hybrid guide shows, so the pattern is analysed.
import 'package:flutter/material.dart'; // ignore: deprecated_member_use
import 'package:flutter_svg/flutter_svg.dart';

import 'habits_assets.dart';

void main() => runApp(const MaterialApp(home: Demo()));

class Demo extends StatelessWidget {
  const Demo({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: FutureBuilder(
        future: loadHabitsData(),
        builder: (context, snapshot) {
          if (!snapshot.hasData) return const SizedBox();
          final data = snapshot.data!;
          final habits = (data['habits'] as List).cast<Map<String, dynamic>>();
          return ListView(
            children: [
              SvgPicture.asset('assets/habits/svg/illustrations/empty-habits.svg'),
              for (final habit in habits.where((h) => h['area'] == 'nutrition'))
                ListTile(
                  leading: HabitsIcon('habits', habit['icon'] as String, color: areaColor(data, habit['area'] as String, Theme.of(context).brightness)),
                  title: Text(habit['name'] as String),
                  subtitle: Text(targetText(data, habit)),
                ),
            ],
          );
        },
      ),
    );
  }
}
