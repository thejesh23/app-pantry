// Uses the tasks helpers the way the hybrid guide shows, so the pattern is analysed.
import 'package:flutter/material.dart'; // ignore: deprecated_member_use
import 'package:flutter_svg/flutter_svg.dart';

import 'tasks_assets.dart';

void main() => runApp(const MaterialApp(home: Demo()));

class Demo extends StatelessWidget {
  const Demo({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: FutureBuilder(
        future: loadTasksData(),
        builder: (context, snapshot) {
          if (!snapshot.hasData) return const SizedBox();
          final data = snapshot.data!;
          final today = dayNumberOf(DateTime.now());
          final task = readQuickAdd(data, 'Pay rent by friday !high #home', today);
          final weekly = (data['recurrences']['recurrences'] as List).firstWhere((item) => item['id'] == 'weekly')['rule'] as Map<String, dynamic>;
          final priorities = (data['priorities']['priorities'] as List).cast<Map<String, dynamic>>();
          return ListView(
            children: [
              SvgPicture.asset('assets/tasks/svg/illustrations/empty-list.svg'),
              ListTile(
                leading: TasksIcon('priorities', task.priority ?? 'none'),
                title: Text(task.title),
                subtitle: Text(dueBucket(data, task.due, today) ?? ''),
              ),
              Row(children: [for (final priority in priorities) TasksIcon('priorities', priority['id'] as String, size: 32)]),
              Text('Repeats next on day ${nextOccurrence(weekly, today, today)}'),
              Text('${percentDone(2, 3)}% done'),
            ],
          );
        },
      ),
    );
  }
}
