import 'package:flutter/material.dart';
import 'package:flutter/physics.dart';

abstract class AppMotion {
  static const Duration quick = Duration(milliseconds: 140);
  static const Duration regular = Duration(milliseconds: 240);
  static const Duration emphasis = Duration(milliseconds: 360);
  static const Duration sheetEnter = Duration(milliseconds: 340);
  static const Duration sheetExit = Duration(milliseconds: 260);
  static const Duration pageTransition = Duration(milliseconds: 350);

  static const Duration fast = quick;
  static const Duration medium = regular;
  static const Duration slow = emphasis;
  static const Duration sectionEntrance = Duration(milliseconds: 420);

  static const Curve enterCurve = Curves.easeOutCubic;
  static const Curve exitCurve = Curves.easeInCubic;
  static const Curve emphasized = Cubic(0.2, 0.0, 0.0, 1.0);
  static const Curve sheetCurve = Cubic(0.0, 0.0, 0.2, 1.0);
  static const Curve standardCurve = enterCurve;
  static const Curve standard = standardCurve;

  /// Bouncy spring for interactive elements (buttons, cards, nav items).
  /// Overshoots slightly, then settles — feels alive.
  static const Curve spring = _SpringCurve(mass: 1, stiffness: 300, damping: 22);

  /// Snappy spring for quick state changes (toggle, select).
  static const Curve springSnap = _SpringCurve(mass: 1, stiffness: 500, damping: 28);

  /// Gentle spring for large movements (page transitions, sheet reveals).
  static const Curve springGentle = _SpringCurve(mass: 1, stiffness: 180, damping: 20);

  /// Dramatic spring for hero moments (onboarding, celebration).
  static const Curve springDramatic = _SpringCurve(mass: 1.2, stiffness: 150, damping: 16);

  static const double pressedScale = 0.96;
  static const double hoverScale = 0.985;
  static const double pressedOpacity = 0.88;
  static const double hoverOpacity = 0.96;

  static const Offset sectionSlideOffset = Offset(0, 0.05);

  static AnimationController createSheetController(TickerProvider vsync) {
    return AnimationController(
      vsync: vsync,
      duration: sheetEnter,
      reverseDuration: sheetExit,
    );
  }
}

class _SpringCurve extends Curve {
  final double mass;
  final double stiffness;
  final double damping;

  const _SpringCurve({
    required this.mass,
    required this.stiffness,
    required this.damping,
  });

  @override
  double transformInternal(double t) {
    final spring = SpringSimulation(
      SpringDescription(mass: mass, stiffness: stiffness, damping: damping),
      0, 1, 0,
    );
    return spring.x(t);
  }
}
