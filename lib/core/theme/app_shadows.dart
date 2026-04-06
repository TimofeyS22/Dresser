import 'package:flutter/material.dart';

import 'app_colors.dart';

abstract class AppShadows {
  static List<BoxShadow> get card => [
        BoxShadow(
          color: AppColors.noir950.withValues(alpha: 0.06),
          blurRadius: 12,
          offset: const Offset(0, 4),
        ),
        BoxShadow(
          color: AppColors.burgundy600.withValues(alpha: 0.03),
          blurRadius: 24,
          offset: const Offset(0, 8),
        ),
      ];

  static List<BoxShadow> get cardElevated => [
        BoxShadow(
          color: AppColors.noir950.withValues(alpha: 0.10),
          blurRadius: 24,
          offset: const Offset(0, 8),
        ),
        BoxShadow(
          color: AppColors.burgundy600.withValues(alpha: 0.06),
          blurRadius: 40,
          offset: const Offset(0, 16),
        ),
      ];

  static List<BoxShadow> get hero => [
        BoxShadow(
          color: AppColors.noir950.withValues(alpha: 0.18),
          blurRadius: 32,
          offset: const Offset(0, 12),
        ),
        BoxShadow(
          color: AppColors.burgundy600.withValues(alpha: 0.08),
          blurRadius: 48,
          offset: const Offset(0, 24),
        ),
      ];

  static List<BoxShadow> get bottomNav => [
        BoxShadow(
          color: AppColors.noir950.withValues(alpha: 0.08),
          blurRadius: 20,
          offset: const Offset(0, -4),
        ),
      ];

  static List<BoxShadow> get modal => [
        BoxShadow(
          color: AppColors.noir950.withValues(alpha: 0.20),
          blurRadius: 40,
          offset: const Offset(0, -12),
        ),
      ];

  static List<BoxShadow> get button => [
        BoxShadow(
          color: AppColors.noir950.withValues(alpha: 0.12),
          blurRadius: 12,
          offset: const Offset(0, 4),
        ),
      ];

  static List<BoxShadow> get glow => [
        BoxShadow(
          color: AppColors.burgundy600.withValues(alpha: 0.25),
          blurRadius: 32,
          spreadRadius: -4,
        ),
      ];

  static List<BoxShadow> get subtle => [
        BoxShadow(
          color: AppColors.noir950.withValues(alpha: 0.04),
          blurRadius: 8,
          offset: const Offset(0, 2),
        ),
      ];

  // Dark mode — velvet depth with smoldering burgundy glow
  static List<BoxShadow> darkCard(Color contextColor) => [
        BoxShadow(
          color: contextColor.withValues(alpha: 0.08),
          blurRadius: 24,
          offset: const Offset(0, 4),
        ),
        BoxShadow(
          color: AppColors.noir950.withValues(alpha: 0.6),
          blurRadius: 16,
          offset: const Offset(0, 2),
        ),
      ];

  static List<BoxShadow> get darkCardElevated => [
        BoxShadow(
          color: AppColors.burgundy600.withValues(alpha: 0.08),
          blurRadius: 32,
          offset: const Offset(0, 8),
        ),
        BoxShadow(
          color: AppColors.noir950.withValues(alpha: 0.7),
          blurRadius: 20,
          offset: const Offset(0, 4),
        ),
      ];

  static List<BoxShadow> get darkHero => [
        BoxShadow(
          color: AppColors.burgundy600.withValues(alpha: 0.15),
          blurRadius: 48,
          offset: const Offset(0, 16),
        ),
        BoxShadow(
          color: AppColors.noir950.withValues(alpha: 0.8),
          blurRadius: 32,
          offset: const Offset(0, 8),
        ),
      ];

  static List<BoxShadow> get darkGlow => [
        BoxShadow(
          color: AppColors.burgundy600.withValues(alpha: 0.12),
          blurRadius: 48,
          spreadRadius: -6,
        ),
        BoxShadow(
          color: AppColors.champagneGold400.withValues(alpha: 0.06),
          blurRadius: 32,
          spreadRadius: -8,
        ),
        BoxShadow(
          color: AppColors.noir950.withValues(alpha: 0.5),
          blurRadius: 16,
        ),
      ];

  static List<BoxShadow> get darkBottomNav => [
        BoxShadow(
          color: AppColors.noir950.withValues(alpha: 0.7),
          blurRadius: 28,
          offset: const Offset(0, -8),
        ),
        BoxShadow(
          color: AppColors.burgundy600.withValues(alpha: 0.06),
          blurRadius: 40,
          offset: const Offset(0, -2),
        ),
      ];

  static List<BoxShadow> get darkSmolder => [
        BoxShadow(
          color: AppColors.burgundy600.withValues(alpha: 0.18),
          blurRadius: 40,
          spreadRadius: -4,
        ),
      ];
}
