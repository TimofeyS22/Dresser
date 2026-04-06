import 'package:flutter/material.dart';
import 'package:iconsax/iconsax.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';

class SubscriptionCard extends StatelessWidget {
  final String planName;
  final String? price;
  final List<String> features;
  final bool isPremium;
  final bool isCurrentPlan;
  final VoidCallback? onSelect;

  const SubscriptionCard({
    super.key,
    required this.planName,
    this.price,
    required this.features,
    this.isPremium = false,
    this.isCurrentPlan = false,
    this.onSelect,
  });

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;

    return Container(
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(AppSpacing.borderRadiusLg),
        gradient: isPremium
            ? const LinearGradient(
                begin: Alignment.topLeft,
                end: Alignment.bottomRight,
                colors: [AppColors.champagneGold400, Color(0xFFE8D5B5)],
              )
            : null,
        border: isPremium
            ? null
            : Border.all(color: scheme.outline, width: 1.5),
        color: isPremium ? null : scheme.surface,
      ),
      padding: const EdgeInsets.all(2),
      child: Container(
        decoration: BoxDecoration(
          borderRadius:
              BorderRadius.circular(AppSpacing.borderRadiusLg - 2),
          color: isPremium ? const Color(0xFF1A1A1A) : scheme.surface,
        ),
        padding: const EdgeInsets.all(AppSpacing.screenPadding),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            _buildHeader(scheme),
            AppSpacing.vSm,
            _buildPrice(scheme),
            AppSpacing.vMd,
            ...features.map((f) => _buildFeatureRow(f, scheme)),
            AppSpacing.vMd,
            _buildButton(scheme),
          ],
        ),
      ),
    );
  }

  Widget _buildHeader(ColorScheme scheme) {
    return Row(
      children: [
        Icon(
          isPremium ? Iconsax.crown5 : Iconsax.user,
          color: isPremium ? AppColors.accent : scheme.onSurface.withValues(alpha: 0.6),
          size: 20,
        ),
        const SizedBox(width: AppSpacing.sm),
        Text(
          planName,
          style: AppTypography.titleMedium.copyWith(
            color: isPremium ? Colors.white : scheme.onSurface,
            fontWeight: FontWeight.w700,
          ),
        ),
        if (isCurrentPlan) ...[
          const Spacer(),
          Container(
            padding: const EdgeInsets.symmetric(
              horizontal: AppSpacing.sm,
              vertical: 2,
            ),
            decoration: BoxDecoration(
              color: AppColors.accent.withValues(alpha: 0.2),
              borderRadius: BorderRadius.circular(AppSpacing.borderRadiusFull),
            ),
            child: Text(
              'Текущий',
              style: AppTypography.labelSmall.copyWith(
                color: AppColors.accent,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
        ],
      ],
    );
  }

  Widget _buildPrice(ColorScheme scheme) {
    if (price == null) {
      return Text(
        'Бесплатно',
        style: AppTypography.headlineMedium.copyWith(
          color: isPremium ? Colors.white : scheme.onSurface,
        ),
      );
    }
    return Row(
      crossAxisAlignment: CrossAxisAlignment.baseline,
      textBaseline: TextBaseline.alphabetic,
      children: [
        Text(
          price!,
          style: AppTypography.headlineMedium.copyWith(
            color: isPremium ? AppColors.accent : scheme.onSurface,
            fontWeight: FontWeight.w700,
          ),
        ),
        const SizedBox(width: AppSpacing.xs),
        Text(
          '/мес',
          style: AppTypography.bodySmall.copyWith(
            color: isPremium
                ? Colors.white.withValues(alpha: 0.5)
                : scheme.onSurface.withValues(alpha: 0.6),
          ),
        ),
      ],
    );
  }

  Widget _buildFeatureRow(String feature, ColorScheme scheme) {
    return Padding(
      padding: const EdgeInsets.only(bottom: AppSpacing.sm),
      child: Row(
        children: [
          Icon(
            Iconsax.tick_circle5,
            size: 18,
            color: isPremium ? AppColors.accent : AppColors.success,
          ),
          const SizedBox(width: AppSpacing.sm),
          Expanded(
            child: Text(
              feature,
              style: AppTypography.bodySmall.copyWith(
                color: isPremium
                    ? Colors.white.withValues(alpha: 0.85)
                    : scheme.onSurface,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildButton(ColorScheme scheme) {
    if (isCurrentPlan) {
      return SizedBox(
        width: double.infinity,
        height: 44,
        child: OutlinedButton(
          onPressed: null,
          style: OutlinedButton.styleFrom(
            side: BorderSide(
              color: isPremium
                  ? AppColors.accent.withValues(alpha: 0.3)
                  : scheme.outline,
            ),
            shape: RoundedRectangleBorder(
              borderRadius:
                  BorderRadius.circular(AppSpacing.borderRadiusMd),
            ),
          ),
          child: Text(
            'Текущий план',
            style: AppTypography.labelMedium.copyWith(
              color: isPremium
                  ? Colors.white.withValues(alpha: 0.5)
                  : scheme.onSurface.withValues(alpha: 0.6),
            ),
          ),
        ),
      );
    }

    return SizedBox(
      width: double.infinity,
      height: 44,
      child: FilledButton(
        onPressed: onSelect,
        style: FilledButton.styleFrom(
          backgroundColor: isPremium ? AppColors.accent : scheme.onSurface,
          foregroundColor: Colors.white,
          shape: RoundedRectangleBorder(
            borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
          ),
        ),
        child: Text(
          'Выбрать',
          style: AppTypography.labelLarge.copyWith(
            color: isPremium ? Colors.white : scheme.surface,
          ),
        ),
      ),
    );
  }
}
