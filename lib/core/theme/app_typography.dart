import 'dart:io' show Platform;

import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'app_colors.dart';

abstract class AppTypography {
  static const _bodyFontFamily = _kBodyFallbackChain;

  static const List<String> _kBodyFallbackChain = [
    '.SF Pro Text',
    'SF Pro Text',
    'Helvetica Neue',
    'Roboto',
    'sans-serif',
  ];

  static const List<String> _kMonoFallbackChain = [
    '.SF Mono',
    'SF Mono',
    'Roboto Mono',
    'monospace',
  ];

  static String get _bodyFamily {
    if (kIsWeb) return 'Roboto';
    try {
      if (Platform.isIOS || Platform.isMacOS) return '.SF Pro Text';
    } catch (_) {}
    return 'Roboto';
  }

  static String get _monoFamily {
    if (kIsWeb) return 'Roboto Mono';
    try {
      if (Platform.isIOS || Platform.isMacOS) return '.SF Mono';
    } catch (_) {}
    return 'Roboto Mono';
  }

  static TextTheme get textTheme => TextTheme(
        displayLarge: _playfair(
          fontSize: 40,
          fontWeight: FontWeight.w700,
          letterSpacing: -0.8,
        ),
        displayMedium: _playfair(
          fontSize: 32,
          fontWeight: FontWeight.w600,
          letterSpacing: -0.5,
        ),
        displaySmall: _playfair(
          fontSize: 26,
          fontWeight: FontWeight.w600,
          letterSpacing: -0.3,
        ),
        headlineLarge: _body(
          fontSize: 22,
          fontWeight: FontWeight.w600,
          height: 1.2,
          letterSpacing: -0.3,
        ),
        headlineMedium: _body(
          fontSize: 20,
          fontWeight: FontWeight.w600,
          height: 1.22,
          letterSpacing: -0.25,
        ),
        headlineSmall: _body(
          fontSize: 18,
          fontWeight: FontWeight.w600,
          height: 1.25,
        ),
        titleLarge: _body(
          fontSize: 17,
          fontWeight: FontWeight.w600,
          height: 1.3,
        ),
        titleMedium: _body(
          fontSize: 15,
          fontWeight: FontWeight.w600,
          height: 1.32,
        ),
        titleSmall: _body(
          fontSize: 13,
          fontWeight: FontWeight.w600,
          height: 1.35,
        ),
        bodyLarge: _body(
          fontSize: 17,
          fontWeight: FontWeight.w400,
          height: 1.5,
        ),
        bodyMedium: _body(
          fontSize: 15,
          fontWeight: FontWeight.w400,
          height: 1.5,
        ),
        bodySmall: _body(
          fontSize: 13,
          fontWeight: FontWeight.w400,
          height: 1.45,
        ),
        labelLarge: _body(
          fontSize: 15,
          fontWeight: FontWeight.w600,
          height: 1.25,
          letterSpacing: 0.05,
        ),
        labelMedium: _body(
          fontSize: 12,
          fontWeight: FontWeight.w600,
          height: 1.25,
          letterSpacing: 0.3,
        ),
        labelSmall: _body(
          fontSize: 11,
          fontWeight: FontWeight.w500,
          letterSpacing: 0.3,
          height: 1.2,
        ),
      );

  static TextStyle _playfair({
    required double fontSize,
    required FontWeight fontWeight,
    double? letterSpacing,
    Color? color,
  }) {
    return GoogleFonts.playfairDisplay(
      fontSize: fontSize,
      fontWeight: fontWeight,
      letterSpacing: letterSpacing,
      color: color ?? AppColors.textPrimary,
    );
  }

  static TextStyle _body({
    required double fontSize,
    required FontWeight fontWeight,
    double? letterSpacing,
    double? height,
    Color? color,
  }) {
    return TextStyle(
      fontFamily: _bodyFamily,
      fontFamilyFallback: _kBodyFallbackChain,
      fontSize: fontSize,
      fontWeight: fontWeight,
      letterSpacing: letterSpacing ?? -0.2,
      height: height,
      color: color ?? AppColors.textPrimary,
    );
  }

  static TextStyle get displayLarge => textTheme.displayLarge!;
  static TextStyle get displayMedium => textTheme.displayMedium!;
  static TextStyle get displaySmall => textTheme.displaySmall!;
  static TextStyle get headlineLarge => textTheme.headlineLarge!;
  static TextStyle get headlineMedium => textTheme.headlineMedium!;
  static TextStyle get headlineSmall => textTheme.headlineSmall!;
  static TextStyle get titleLarge => textTheme.titleLarge!;
  static TextStyle get titleMedium => textTheme.titleMedium!;
  static TextStyle get titleSmall => textTheme.titleSmall!;
  static TextStyle get bodyLarge => textTheme.bodyLarge!;
  static TextStyle get bodyMedium => textTheme.bodyMedium!;
  static TextStyle get bodySmall => textTheme.bodySmall!;
  static TextStyle get labelLarge => textTheme.labelLarge!;
  static TextStyle get labelMedium => textTheme.labelMedium!;
  static TextStyle get labelSmall => textTheme.labelSmall!;

  static TextStyle h3(BuildContext context) =>
      Theme.of(context).textTheme.headlineSmall!;

  static TextStyle body1(BuildContext context) =>
      Theme.of(context).textTheme.bodyLarge!;

  static TextStyle body2(BuildContext context) =>
      Theme.of(context).textTheme.bodyMedium!;

  static TextStyle caption(BuildContext context) =>
      Theme.of(context).textTheme.labelSmall!;

  static TextStyle get price => TextStyle(
        fontFamily: _monoFamily,
        fontFamilyFallback: _kMonoFallbackChain,
        fontSize: 16,
        fontWeight: FontWeight.w600,
        fontFeatures: const [FontFeature.tabularFigures()],
      );

  static TextStyle get priceOld => TextStyle(
        fontFamily: _monoFamily,
        fontFamilyFallback: _kMonoFallbackChain,
        fontSize: 14,
        fontWeight: FontWeight.w400,
        fontFeatures: const [FontFeature.tabularFigures()],
        decoration: TextDecoration.lineThrough,
      );

  static TextStyle get priceDiscount => TextStyle(
        fontFamily: _monoFamily,
        fontFamilyFallback: _kMonoFallbackChain,
        fontSize: 16,
        fontWeight: FontWeight.w600,
        fontFeatures: const [FontFeature.tabularFigures()],
      );

  static TextStyle get editorial => GoogleFonts.playfairDisplay(
        fontSize: 14,
        fontWeight: FontWeight.w400,
        fontStyle: FontStyle.italic,
        height: 1.6,
        letterSpacing: 0.1,
        color: AppColors.textSecondary,
      );

  static TextStyle get overline => _body(
        fontSize: 10,
        fontWeight: FontWeight.w600,
        letterSpacing: 2.0,
        height: 1.2,
      );
}
