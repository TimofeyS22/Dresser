import 'package:flutter/material.dart';
import 'package:iconsax/iconsax.dart';

import '../../core/theme/app_spacing.dart';
import '../../core/theme/app_typography.dart';
import 'dresser_loading.dart';

enum ScreenStateType { loading, empty, error, offline }

class AppScreenState extends StatelessWidget {
  final ScreenStateType type;
  final String title;
  final String? message;
  final String? actionLabel;
  final VoidCallback? onAction;

  const AppScreenState({
    super.key,
    required this.type,
    required this.title,
    this.message,
    this.actionLabel,
    this.onAction,
  });

  IconData get _icon => switch (type) {
        ScreenStateType.loading => Iconsax.refresh,
        ScreenStateType.empty => Iconsax.search_status,
        ScreenStateType.error => Iconsax.warning_2,
        ScreenStateType.offline => Iconsax.wifi_square,
      };

  @override
  Widget build(BuildContext context) {
    if (type == ScreenStateType.loading) {
      return Center(
        child: Padding(
          padding: AppSpacing.screenAll,
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              const DresserLoading(size: 48, showLabel: true),
              AppSpacing.vMd,
              Text(
                title,
                style: AppTypography.titleMedium.copyWith(
                  color: Theme.of(context).colorScheme.onSurface.withValues(alpha: 0.78),
                ),
                textAlign: TextAlign.center,
              ),
            ],
          ),
        ),
      );
    }

    return Center(
      child: Padding(
        padding: AppSpacing.screenAll,
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Container(
              width: 68,
              height: 68,
              decoration: BoxDecoration(
                color: Theme.of(context).colorScheme.surfaceContainerHighest,
                borderRadius: BorderRadius.circular(AppSpacing.borderRadiusLg),
              ),
              child: Icon(
                _icon,
                color: Theme.of(context).colorScheme.onSurface.withValues(alpha: 0.75),
                size: 32,
              ),
            ),
            AppSpacing.vLg,
            Text(
              title,
              textAlign: TextAlign.center,
              style: AppTypography.titleLarge.copyWith(
                fontWeight: FontWeight.w600,
                color: Theme.of(context).colorScheme.onSurface,
              ),
            ),
            if (message != null) ...[
              AppSpacing.vSm,
              Text(
                message!,
                textAlign: TextAlign.center,
                style: AppTypography.bodyMedium.copyWith(
                  color: Theme.of(context).colorScheme.onSurface.withValues(alpha: 0.7),
                ),
              ),
            ],
            if (actionLabel != null && onAction != null) ...[
              AppSpacing.vLg,
              FilledButton(onPressed: onAction, child: Text(actionLabel!)),
            ],
          ],
        ),
      ),
    );
  }
}
