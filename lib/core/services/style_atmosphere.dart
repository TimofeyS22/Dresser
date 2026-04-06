import 'package:flutter/material.dart';
import 'package:hive_flutter/hive_flutter.dart';

import '../theme/app_colors.dart';

abstract class StyleAtmosphere {
  static const _colorMap = {
    'black': Color(0xFF1A1A1A),
    'white': Color(0xFFF5F5F5),
    'beige': Color(0xFFD4C4A8),
    'gray': Color(0xFF8E8E8E),
    'navy': Color(0xFF1B2A4A),
    'blue': Color(0xFF5B9BD5),
    'brown': Color(0xFF6B4226),
    'green': Color(0xFF4A7C59),
    'olive': Color(0xFF6B7B3A),
    'red': Color(0xFFB83232),
    'burgundy': Color(0xFF6B1D2A),
    'pink': Color(0xFFD4829C),
    'purple': Color(0xFF6A3B7B),
    'yellow': Color(0xFFD4B83D),
    'orange': Color(0xFFD4783D),
    'terracotta': Color(0xFFC06044),
  };

  static const _warmStyles = ['romantic', 'boho', 'elegant'];
  static const _coolStyles = ['minimal', 'streetwear', 'techwear'];

  static Color feedTint(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final data = _readOnboardingData();
    if (data == null) return Colors.transparent;

    final colors = (data['favorite_colors'] as List?)?.cast<String>() ?? [];
    final styles = (data['styles'] as List?)?.cast<String>() ?? [];

    final warmScore = styles.where((s) => _warmStyles.contains(s)).length;
    final coolScore = styles.where((s) => _coolStyles.contains(s)).length;

    if (colors.isNotEmpty) {
      final primaryColor = _colorMap[colors.first];
      if (primaryColor != null) {
        return primaryColor.withValues(alpha: isDark ? 0.04 : 0.025);
      }
    }

    if (warmScore > coolScore) {
      return AppColors.champagneGold400.withValues(alpha: isDark ? 0.03 : 0.02);
    } else if (coolScore > warmScore) {
      return AppColors.sage500.withValues(alpha: isDark ? 0.03 : 0.02);
    }

    return Colors.transparent;
  }

  static LinearGradient feedGradient(BuildContext context) {
    final tint = feedTint(context);
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final scaffoldBg = Theme.of(context).scaffoldBackgroundColor;
    final bgColor = isDark ? const Color(0xFF0B0C0E) : scaffoldBg;

    if (tint == Colors.transparent) {
      return LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: [bgColor, bgColor],
      );
    }

    final tintedTop = Color.lerp(bgColor, tint, isDark ? 0.6 : 1.0)!;
    return LinearGradient(
      begin: Alignment.topCenter,
      end: const Alignment(0, 0.4),
      colors: [tintedTop, bgColor],
    );
  }

  static Map<String, dynamic>? _readOnboardingData() {
    try {
      final box = Hive.box('settings');
      final raw = box.get('onboarding_data') as Map<dynamic, dynamic>?;
      return raw?.cast<String, dynamic>();
    } catch (_) {
      return null;
    }
  }
}
