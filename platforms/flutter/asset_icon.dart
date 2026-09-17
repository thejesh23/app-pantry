// An icon from any exported category, tinted with the surrounding icon colour.
// Shared by every category's Flutter code. Needs flutter_svg.
//
//     AssetIcon('fitness', 'equipment', 'dumbbell')
//
// Analysed and tested by `make check-platforms ONLY=flutter`.

import 'package:flutter/widgets.dart';
import 'package:flutter_svg/flutter_svg.dart';

class AssetIcon extends StatelessWidget {
  const AssetIcon(this.category, this.group, this.name, {super.key, this.size = 24, this.color});

  /// The category folder under assets/, for example 'fitness'.
  final String category;
  final String group;
  final String name;
  final double size;
  final Color? color;

  @override
  Widget build(BuildContext context) {
    final tint = color ?? IconTheme.of(context).color ?? const Color(0xFF000000);
    return SvgPicture.asset(
      'assets/$category/svg/icons/$group/$name.svg',
      width: size,
      height: size,
      colorFilter: ColorFilter.mode(tint, BlendMode.srcIn),
    );
  }
}
