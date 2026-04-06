import 'package:flutter/services.dart';

abstract class AppHaptics {
  static void tap() => HapticFeedback.lightImpact();

  static void select() => HapticFeedback.selectionClick();

  static void confirm() => HapticFeedback.mediumImpact();

  static void success() => HapticFeedback.heavyImpact();

  static void swipe() => HapticFeedback.selectionClick();

  static void error() => HapticFeedback.heavyImpact();

  static void navigate() => HapticFeedback.lightImpact();

  static void save() => HapticFeedback.mediumImpact();

  static void milestone() {
    HapticFeedback.heavyImpact();
    Future.delayed(const Duration(milliseconds: 100), HapticFeedback.mediumImpact);
    Future.delayed(const Duration(milliseconds: 200), HapticFeedback.lightImpact);
  }

  static void tabHome() => HapticFeedback.selectionClick();
  static void tabDiscover() => HapticFeedback.selectionClick();
  static void tabStylist() => HapticFeedback.mediumImpact();
  static void tabShop() => HapticFeedback.selectionClick();
  static void tabWardrobe() => HapticFeedback.selectionClick();

  static void swipeLike() => HapticFeedback.mediumImpact();
  static void swipeDislike() => HapticFeedback.lightImpact();
  static void swipeSuperLike() => HapticFeedback.heavyImpact();
  static void swipeUndo() => HapticFeedback.selectionClick();
}
