import 'package:flutter/material.dart';

import '../../core/theme/app_colors.dart';
import '../../core/theme/app_spacing.dart';
import '../models/product_model.dart';

class MarketplaceBadge extends StatelessWidget {
  final Marketplace marketplace;

  const MarketplaceBadge({
    super.key,
    required this.marketplace,
  });

  Color get _brandColor => switch (marketplace) {
        Marketplace.befree => AppColors.befree,
        Marketplace.zarina => AppColors.zarina,
        Marketplace.lime => AppColors.lime,
        Marketplace.gloriaJeans => AppColors.gloriaJeans,
        Marketplace.twelveStoreez => AppColors.twelveStoreez,
        Marketplace.oodji => AppColors.oodji,
        Marketplace.sela => AppColors.sela,
        Marketplace.loveRepublic => AppColors.loveRepublic,
        Marketplace.lichi => AppColors.lichi,
        Marketplace.monochrome => AppColors.monochrome,
      };

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final effectiveBrand = _brandColor.value == 0xFF1A1A1A && isDark
        ? const Color(0xFFE7E8EC)
        : _brandColor;
    return Container(
      padding: const EdgeInsets.symmetric(
        horizontal: AppSpacing.sm,
        vertical: AppSpacing.xs,
      ),
      decoration: BoxDecoration(
        color: effectiveBrand.withValues(alpha: isDark ? 0.2 : 0.15),
        borderRadius: BorderRadius.circular(AppSpacing.borderRadiusSm),
        border: Border.all(
          color: effectiveBrand.withValues(alpha: 0.5),
          width: 1,
        ),
      ),
      child: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: 88),
        child: Text(
          marketplace.displayName,
          maxLines: 1,
          overflow: TextOverflow.ellipsis,
          style: TextStyle(
            fontSize: 11,
            fontWeight: FontWeight.w600,
            color: effectiveBrand,
            letterSpacing: 0.25,
          ),
        ),
      ),
    );
  }
}
