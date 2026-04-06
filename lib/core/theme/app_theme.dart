import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'app_colors.dart';
import 'app_motion.dart';
import 'app_spacing.dart';
import 'app_typography.dart';

abstract class AppTheme {
  static ThemeData get light => ThemeData(
        useMaterial3: true,
        brightness: Brightness.light,
        scaffoldBackgroundColor: AppColors.background,
        colorScheme: const ColorScheme.light(
          primary: AppColors.primary,
          secondary: AppColors.secondary,
          tertiary: AppColors.burgundy600,
          surface: AppColors.surface,
          error: AppColors.error,
          onPrimary: AppColors.textOnPrimary,
          onSecondary: AppColors.textPrimary,
          onSurface: AppColors.textPrimary,
          onError: AppColors.textOnPrimary,
          outline: AppColors.border,
          surfaceContainerHighest: AppColors.surfaceVariant,
        ),
        textTheme: AppTypography.textTheme,
        appBarTheme: AppBarTheme(
          backgroundColor: AppColors.background,
          foregroundColor: AppColors.textPrimary,
          elevation: 0,
          scrolledUnderElevation: 0.5,
          centerTitle: true,
          systemOverlayStyle: const SystemUiOverlayStyle(
            statusBarColor: Colors.transparent,
            statusBarIconBrightness: Brightness.dark,
          ),
          titleTextStyle: AppTypography.titleLarge,
        ),
        bottomNavigationBarTheme: BottomNavigationBarThemeData(
          backgroundColor: AppColors.background,
          selectedItemColor: AppColors.primary,
          unselectedItemColor: AppColors.textSecondary,
          type: BottomNavigationBarType.fixed,
          elevation: 0,
          selectedLabelStyle: AppTypography.labelSmall.copyWith(fontWeight: FontWeight.w500),
          unselectedLabelStyle: AppTypography.labelSmall.copyWith(fontWeight: FontWeight.w400),
        ),
        cardTheme: CardThemeData(
          color: AppColors.background,
          elevation: 0,
          margin: EdgeInsets.zero,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(AppSpacing.borderRadiusLg),
          ),
          shadowColor: AppColors.noir950.withValues(alpha: 0.12),
        ),
        elevatedButtonTheme: ElevatedButtonThemeData(
          style: ButtonStyle(
            animationDuration: AppMotion.fast,
            backgroundColor: WidgetStateProperty.resolveWith((states) {
              if (states.contains(WidgetState.disabled)) {
                return AppColors.textTertiary;
              }
              return AppColors.primary;
            }),
            foregroundColor:
                const WidgetStatePropertyAll<Color>(AppColors.textOnPrimary),
            overlayColor: WidgetStateProperty.resolveWith((states) {
              if (states.contains(WidgetState.pressed)) {
                return Colors.white.withValues(alpha: 0.12);
              }
              if (states.contains(WidgetState.hovered)) {
                return Colors.white.withValues(alpha: 0.08);
              }
              if (states.contains(WidgetState.focused)) {
                return Colors.white.withValues(alpha: 0.1);
              }
              return Colors.transparent;
            }),
            minimumSize: const WidgetStatePropertyAll(Size(64, 52)),
            elevation: const WidgetStatePropertyAll(0),
            shape: WidgetStatePropertyAll(
              RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
              ),
            ),
            textStyle: WidgetStatePropertyAll(
              AppTypography.titleMedium.copyWith(fontSize: 16),
            ),
          ),
        ),
        filledButtonTheme: FilledButtonThemeData(
          style: ButtonStyle(
            animationDuration: AppMotion.fast,
            backgroundColor: WidgetStateProperty.resolveWith((states) {
              if (states.contains(WidgetState.disabled)) {
                return AppColors.textTertiary;
              }
              return AppColors.primary;
            }),
            foregroundColor:
                const WidgetStatePropertyAll<Color>(AppColors.textOnPrimary),
            overlayColor: WidgetStateProperty.resolveWith((states) {
              if (states.contains(WidgetState.pressed)) {
                return Colors.white.withValues(alpha: 0.12);
              }
              if (states.contains(WidgetState.hovered)) {
                return Colors.white.withValues(alpha: 0.08);
              }
              return Colors.transparent;
            }),
            minimumSize: const WidgetStatePropertyAll(Size(64, 52)),
            shape: WidgetStatePropertyAll(
              RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
              ),
            ),
            textStyle: WidgetStatePropertyAll(AppTypography.titleMedium),
          ),
        ),
        outlinedButtonTheme: OutlinedButtonThemeData(
          style: ButtonStyle(
            animationDuration: AppMotion.fast,
            foregroundColor:
                const WidgetStatePropertyAll<Color>(AppColors.primary),
            minimumSize: const WidgetStatePropertyAll(Size(64, 52)),
            side: WidgetStateProperty.resolveWith((states) {
              if (states.contains(WidgetState.hovered)) {
                return const BorderSide(color: AppColors.accent, width: 1.2);
              }
              return const BorderSide(color: AppColors.primary, width: 1);
            }),
            shape: WidgetStatePropertyAll(
              RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
              ),
            ),
            overlayColor: WidgetStateProperty.resolveWith((states) {
              if (states.contains(WidgetState.pressed)) {
                return AppColors.primary.withValues(alpha: 0.08);
              }
              if (states.contains(WidgetState.hovered)) {
                return AppColors.primary.withValues(alpha: 0.05);
              }
              return Colors.transparent;
            }),
            textStyle: WidgetStatePropertyAll(AppTypography.titleMedium),
          ),
        ),
        textButtonTheme: TextButtonThemeData(
          style: ButtonStyle(
            animationDuration: AppMotion.fast,
            foregroundColor:
                const WidgetStatePropertyAll<Color>(AppColors.accent),
            shape: WidgetStatePropertyAll(
              RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
              ),
            ),
            overlayColor: WidgetStateProperty.resolveWith((states) {
              if (states.contains(WidgetState.pressed)) {
                return AppColors.accent.withValues(alpha: 0.12);
              }
              if (states.contains(WidgetState.hovered)) {
                return AppColors.accent.withValues(alpha: 0.08);
              }
              return Colors.transparent;
            }),
            textStyle: WidgetStatePropertyAll(AppTypography.titleMedium.copyWith(fontWeight: FontWeight.w500)),
          ),
        ),
        iconButtonTheme: IconButtonThemeData(
          style: ButtonStyle(
            animationDuration: AppMotion.fast,
            overlayColor: WidgetStateProperty.resolveWith((states) {
              if (states.contains(WidgetState.pressed)) {
                return AppColors.primary.withValues(alpha: 0.1);
              }
              if (states.contains(WidgetState.hovered)) {
                return AppColors.primary.withValues(alpha: 0.06);
              }
              return Colors.transparent;
            }),
          ),
        ),
        inputDecorationTheme: InputDecorationTheme(
          filled: true,
          fillColor: AppColors.surfaceVariant,
          contentPadding:
              const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
          border: OutlineInputBorder(
            borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
            borderSide: BorderSide.none,
          ),
          enabledBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
            borderSide: BorderSide.none,
          ),
          focusedBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
            borderSide: const BorderSide(color: AppColors.burgundy600, width: 1.5),
          ),
          errorBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
            borderSide: const BorderSide(color: AppColors.error, width: 1),
          ),
          hintStyle: AppTypography.bodyMedium.copyWith(
            color: AppColors.textSecondary.withValues(alpha: 0.6),
          ),
          labelStyle: AppTypography.bodySmall.copyWith(
            fontSize: 14,
            color: AppColors.textSecondary,
          ),
        ),
        chipTheme: ChipThemeData(
          backgroundColor: AppColors.surfaceVariant,
          selectedColor: AppColors.primary,
          labelStyle: AppTypography.bodySmall.copyWith(
            fontWeight: FontWeight.w500,
          ),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(AppSpacing.borderRadiusFull),
          ),
          side: BorderSide.none,
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
        ),
        bottomSheetTheme: BottomSheetThemeData(
          backgroundColor: AppColors.surface.withValues(alpha: 0.92),
          shape: const RoundedRectangleBorder(
            borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
          ),
          showDragHandle: true,
          dragHandleColor: AppColors.border,
        ),
        dividerTheme: const DividerThemeData(
          color: AppColors.divider,
          thickness: 1,
          space: 0,
        ),
        progressIndicatorTheme: const ProgressIndicatorThemeData(
          color: AppColors.accent,
          linearTrackColor: AppColors.surfaceVariant,
        ),
        snackBarTheme: SnackBarThemeData(
          behavior: SnackBarBehavior.floating,
          backgroundColor: AppColors.primary,
          contentTextStyle: AppTypography.bodyMedium.copyWith(
            color: AppColors.textOnPrimary,
          ),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
          ),
        ),
      );

  static ThemeData get dark => ThemeData(
        useMaterial3: true,
        brightness: Brightness.dark,
        scaffoldBackgroundColor: const Color(0xFF0B0C0E),
        colorScheme: ColorScheme.dark(
          primary: AppColors.darkAccent,
          secondary: AppColors.darkSurfaceVariant,
          tertiary: const Color(0xFFBF4D66),
          surface: const Color(0xFF111215),
          error: const Color(0xFFCF6679),
          onPrimary: const Color(0xFF0B0C0E),
          onSecondary: AppColors.darkTextPrimary,
          onSurface: const Color(0xFFF0ECE6),
          onError: const Color(0xFF0B0C0E),
          outline: const Color(0xFF2A2B2F),
          surfaceContainerHighest: const Color(0xFF1A1B1F),
          inverseSurface: AppColors.champagneGold400.withValues(alpha: 0.06),
        ),
        textTheme: AppTypography.textTheme.apply(
          bodyColor: AppColors.darkTextPrimary,
          displayColor: AppColors.darkTextPrimary,
        ),
        appBarTheme: const AppBarTheme(
          backgroundColor: Color(0xFF0B0C0E),
          foregroundColor: Color(0xFFF0ECE6),
          elevation: 0,
          scrolledUnderElevation: 0,
          centerTitle: true,
          systemOverlayStyle: SystemUiOverlayStyle(
            statusBarColor: Colors.transparent,
            statusBarIconBrightness: Brightness.light,
          ),
        ),
        bottomNavigationBarTheme: const BottomNavigationBarThemeData(
          backgroundColor: Color(0xFF0B0C0E),
          selectedItemColor: Color(0xFFBF4D66),
          unselectedItemColor: Color(0xFF6B6C72),
          type: BottomNavigationBarType.fixed,
          elevation: 0,
        ),
        cardTheme: CardThemeData(
          color: AppColors.darkSurface,
          elevation: 0,
          margin: EdgeInsets.zero,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(16),
          ),
        ),
        filledButtonTheme: FilledButtonThemeData(
          style: ButtonStyle(
            animationDuration: AppMotion.fast,
            backgroundColor:
                const WidgetStatePropertyAll<Color>(AppColors.darkAccent),
            foregroundColor:
                const WidgetStatePropertyAll<Color>(AppColors.darkBackground),
            overlayColor: WidgetStateProperty.resolveWith((states) {
              if (states.contains(WidgetState.pressed)) {
                return AppColors.darkBackground.withValues(alpha: 0.12);
              }
              if (states.contains(WidgetState.hovered)) {
                return AppColors.darkBackground.withValues(alpha: 0.08);
              }
              return Colors.transparent;
            }),
            minimumSize: const WidgetStatePropertyAll(Size(64, 52)),
            shape: WidgetStatePropertyAll(
              RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
              ),
            ),
            textStyle: WidgetStatePropertyAll(AppTypography.titleMedium),
          ),
        ),
        outlinedButtonTheme: OutlinedButtonThemeData(
          style: ButtonStyle(
            animationDuration: AppMotion.fast,
            foregroundColor:
                const WidgetStatePropertyAll<Color>(AppColors.darkTextPrimary),
            minimumSize: const WidgetStatePropertyAll(Size(64, 52)),
            side: const WidgetStatePropertyAll(
              BorderSide(color: AppColors.darkBorder),
            ),
            shape: WidgetStatePropertyAll(
              RoundedRectangleBorder(
                borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
              ),
            ),
            overlayColor: WidgetStateProperty.resolveWith((states) {
              if (states.contains(WidgetState.pressed)) {
                return AppColors.darkAccent.withValues(alpha: 0.1);
              }
              if (states.contains(WidgetState.hovered)) {
                return AppColors.darkAccent.withValues(alpha: 0.07);
              }
              return Colors.transparent;
            }),
            textStyle: WidgetStatePropertyAll(AppTypography.titleMedium),
          ),
        ),
        inputDecorationTheme: InputDecorationTheme(
          filled: true,
          fillColor: AppColors.darkSurfaceVariant,
          contentPadding:
              const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
          border: OutlineInputBorder(
            borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
            borderSide: BorderSide.none,
          ),
          enabledBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
            borderSide: BorderSide.none,
          ),
          focusedBorder: OutlineInputBorder(
            borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
            borderSide: const BorderSide(color: AppColors.burgundy600, width: 1.5),
          ),
          hintStyle: AppTypography.bodyMedium.copyWith(
            color: AppColors.darkTextSecondary.withValues(alpha: 0.6),
          ),
          labelStyle: AppTypography.bodySmall.copyWith(
            fontSize: 14,
            color: AppColors.darkTextSecondary,
          ),
        ),
        chipTheme: ChipThemeData(
          backgroundColor: AppColors.darkSurfaceVariant,
          selectedColor: AppColors.darkAccent.withValues(alpha: 0.18),
          labelStyle: AppTypography.bodySmall.copyWith(
            fontWeight: FontWeight.w500,
            color: AppColors.darkTextPrimary,
          ),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(AppSpacing.borderRadiusFull),
          ),
          side: BorderSide.none,
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
        ),
        dividerTheme: const DividerThemeData(
          color: AppColors.darkBorder,
          thickness: 1,
          space: 0,
        ),
        bottomSheetTheme: BottomSheetThemeData(
          backgroundColor: AppColors.darkSurface.withValues(alpha: 0.88),
          shape: const RoundedRectangleBorder(
            borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
          ),
          showDragHandle: true,
          dragHandleColor: AppColors.darkBorder,
        ),
        snackBarTheme: SnackBarThemeData(
          behavior: SnackBarBehavior.floating,
          backgroundColor: AppColors.darkSurfaceVariant,
          contentTextStyle: AppTypography.bodyMedium.copyWith(
            color: AppColors.darkTextPrimary,
          ),
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
          ),
        ),
      );
}
