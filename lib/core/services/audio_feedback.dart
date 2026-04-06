import 'package:flutter/services.dart';

import '../utils/haptics.dart';

abstract class AudioFeedback {
  static bool _enabled = true;

  static void setEnabled(bool enabled) => _enabled = enabled;
  static bool get isEnabled => _enabled;

  static void save() {
    AppHaptics.save();
    if (_enabled) _playSystemSound(1003);
  }

  static void swipeLike() {
    AppHaptics.swipeLike();
    if (_enabled) _playSystemSound(1004);
  }

  static void swipeSuperLike() {
    AppHaptics.swipeSuperLike();
    if (_enabled) _playSystemSound(1025);
  }

  static void swipeDislike() {
    AppHaptics.swipeDislike();
  }

  static void milestone() {
    AppHaptics.milestone();
    if (_enabled) _playSystemSound(1025);
  }

  static void navigate() {
    AppHaptics.navigate();
  }

  static void error() {
    AppHaptics.error();
    if (_enabled) _playSystemSound(1006);
  }

  static void _playSystemSound(int soundId) {
    try {
      SystemSound.play(SystemSoundType.click);
    } catch (_) {}
  }
}
