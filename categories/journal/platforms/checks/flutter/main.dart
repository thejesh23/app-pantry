// Uses the journal helpers the way the hybrid guide shows, so the pattern is analysed.
import 'package:flutter/material.dart'; // ignore: deprecated_member_use
import 'package:flutter_svg/flutter_svg.dart';

import 'journal_assets.dart';

void main() => runApp(const MaterialApp(home: Demo()));

class Demo extends StatelessWidget {
  const Demo({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: FutureBuilder(
        future: loadJournalData(),
        builder: (context, snapshot) {
          if (!snapshot.hasData) return const SizedBox();
          final data = snapshot.data!;
          final today = dayNumberOf(DateTime.now());
          final prompt = promptOn(data, today);
          final moods = (data['moods']['moods'] as List).cast<Map<String, dynamic>>();
          return ListView(
            children: [
              SvgPicture.asset('assets/journal/svg/illustrations/empty-journal.svg'),
              ListTile(leading: const JournalIcon('ui', 'prompt'), title: Text(prompt == null ? 'No prompts' : prompt['text'] as String)),
              Row(children: [for (final mood in moods) JournalIcon('moods', mood['id'] as String, size: 32)]),
              Text('${currentStreak([today - 2, today - 1], today)} days in a row'),
            ],
          );
        },
      ),
    );
  }
}
