import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../shared/widgets/app_entrance.dart';
import '../../../../shared/widgets/app_tap_scale.dart';

class MarketplaceStep extends StatelessWidget {
  final List<String> selectedMarketplaces;
  final ValueChanged<List<String>> onMarketplacesChanged;

  const MarketplaceStep({
    super.key,
    required this.selectedMarketplaces,
    required this.onMarketplacesChanged,
  });

  static const List<({String label, Color color})> _marketplaces = [
    (label: 'Befree', color: AppColors.befree),
    (label: 'Zarina', color: AppColors.zarina),
    (label: 'Lime', color: AppColors.lime),
    (label: 'Gloria Jeans', color: AppColors.gloriaJeans),
    (label: '12 STOREEZ', color: AppColors.twelveStoreez),
    (label: 'oodji', color: AppColors.oodji),
    (label: 'SELA', color: AppColors.sela),
    (label: 'Love Republic', color: AppColors.loveRepublic),
    (label: 'LICHI', color: AppColors.lichi),
    (label: 'MONOCHROME', color: AppColors.monochrome),
    (label: "O'STIN", color: AppColors.ostin),
    (label: 'ТВОЕ', color: AppColors.tvoe),
    (label: 'Mango', color: AppColors.mango),
    (label: 'FINN FLARE', color: AppColors.finnFlare),
    (label: 'Henderson', color: AppColors.henderson),
    (label: 'Ekonika', color: AppColors.ekonika),
    (label: 'Respect', color: AppColors.respect),
    (label: 'POMPA', color: AppColors.pompa),
    (label: 'Charuel', color: AppColors.charuel),
    (label: 'Tezenis', color: AppColors.tezenis),
  ];

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: AppSpacing.screenAll,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          AppEntrance(
            delay: const Duration(milliseconds: 60),
            child: Text(
              'Где вы обычно покупаете одежду?',
              style: Theme.of(context).textTheme.headlineMedium,
            ),
          ),
          AppSpacing.vSm,
          AppEntrance(
            delay: const Duration(milliseconds: 110),
            child: Text(
              'Выберите один или несколько брендов',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Theme.of(context).colorScheme.onSurface.withValues(alpha: 0.65),
                  ),
            ),
          ),
          AppSpacing.vLg,
          ..._marketplaces.asMap().entries.map((entry) {
            final mp = entry.value;
            final isSelected = selectedMarketplaces.contains(mp.label);
            return AppEntrance(
              delay: Duration(milliseconds: 160 + entry.key * 50),
              child: Padding(
                padding: const EdgeInsets.only(bottom: AppSpacing.sm),
                child: _MarketplaceCard(
                  label: mp.label,
                  brandColor: mp.color,
                  isSelected: isSelected,
                  onTap: () {
                    HapticFeedback.selectionClick();
                    onMarketplacesChanged(_toggleMarketplace(mp.label));
                  },
                ),
              ),
            );
          }),
        ],
      ),
    );
  }

  List<String> _toggleMarketplace(String label) {
    if (selectedMarketplaces.contains(label)) {
      return selectedMarketplaces.where((s) => s != label).toList();
    }
    return [...selectedMarketplaces, label];
  }
}

class _MarketplaceCard extends StatelessWidget {
  final String label;
  final Color brandColor;
  final bool isSelected;
  final VoidCallback onTap;

  const _MarketplaceCard({
    required this.label,
    required this.brandColor,
    required this.isSelected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final toosDark = brandColor.computeLuminance() < 0.1;
    final effectiveBrandColor = toosDark && isDark
        ? const Color(0xFFE8E8EA)
        : brandColor;
    final brandBadgeBackground = toosDark && isDark
        ? effectiveBrandColor.withValues(alpha: 0.14)
        : effectiveBrandColor.withValues(alpha: 0.2);
    return AppTapScale(
      onTap: onTap,
      child: AnimatedContainer(
          duration: AppMotion.fast,
          curve: AppMotion.standard,
          padding: const EdgeInsets.symmetric(
            horizontal: AppSpacing.lg,
            vertical: AppSpacing.md,
          ),
          decoration: BoxDecoration(
            gradient: LinearGradient(
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
              colors: isSelected
                  ? [
                      effectiveBrandColor.withValues(alpha: isDark ? 0.2 : 0.12),
                      Theme.of(context).colorScheme.surface,
                    ]
                  : [
                      Theme.of(context).colorScheme.surfaceContainerHighest.withValues(alpha: 0.6),
                      Theme.of(context).colorScheme.surface,
                    ],
            ),
            borderRadius:
                BorderRadius.circular(AppSpacing.borderRadiusMd),
            border: Border.all(
              color: isSelected
                  ? effectiveBrandColor
                  : Theme.of(context).colorScheme.outline.withValues(alpha: 0.5),
              width: isSelected ? 2 : 1,
            ),
          ),
          child: Row(
            children: [
              Container(
                width: 48,
                height: 48,
                decoration: BoxDecoration(
                  color: brandBadgeBackground,
                  borderRadius:
                      BorderRadius.circular(AppSpacing.borderRadiusSm),
                ),
                child: Center(
                  child: Text(
                    label.isNotEmpty ? label[0] : '',
                    style: Theme.of(context).textTheme.titleLarge?.copyWith(
                          color: effectiveBrandColor,
                          fontWeight: FontWeight.w700,
                        ),
                  ),
                ),
              ),
              AppSpacing.hMd,
              Expanded(
                child: Text(
                  label,
                  style: Theme.of(context).textTheme.titleMedium?.copyWith(
                        color: isSelected
                            ? Theme.of(context).colorScheme.onSurface
                            : Theme.of(context).colorScheme.onSurface,
                        fontWeight:
                            isSelected ? FontWeight.w600 : FontWeight.w500,
                      ),
                ),
              ),
              AnimatedContainer(
                duration: AppMotion.fast,
                curve: AppMotion.standard,
                width: 24,
                height: 24,
                decoration: BoxDecoration(
                  color: isSelected ? effectiveBrandColor : Colors.transparent,
                  shape: BoxShape.circle,
                  border: Border.all(
                    color: isSelected
                        ? effectiveBrandColor
                        : Theme.of(context).colorScheme.outline.withValues(alpha: 0.5),
                    width: 2,
                  ),
                ),
                child: isSelected
                    ? Icon(
                        Icons.check_rounded,
                        size: 16,
                        color: brandColor.computeLuminance() > 0.5
                            ? AppColors.primary
                            : AppColors.textOnPrimary,
                      )
                    : null,
              ),
            ],
          ),
        ),
    );
  }
}
