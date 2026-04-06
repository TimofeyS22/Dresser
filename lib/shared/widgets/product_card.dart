import 'package:flutter/material.dart';
import 'package:iconsax/iconsax.dart';

import '../../core/theme/app_shadows.dart';
import '../../core/theme/app_spacing.dart';
import '../../core/theme/app_typography.dart';
import '../models/product_model.dart';
import 'animated_heart_button.dart';
import 'app_cached_image.dart';
import 'premium_card_mode.dart';
import 'app_tap_scale.dart';
import 'marketplace_badge.dart';

class ProductCard extends StatelessWidget {
  final ProductModel product;
  final VoidCallback? onTap;
  final VoidCallback? onSave;
  final PremiumCardMode mode;

  const ProductCard({
    super.key,
    required this.product,
    this.onTap,
    this.onSave,
    this.mode = PremiumCardMode.business,
  });

  @override
  Widget build(BuildContext context) {
    return AppTapScale(
      onTap: onTap,
      child: Semantics(
        button: true,
        label: 'Товар ${product.name}, маркетплейс ${product.marketplace.displayName}',
        child: LayoutBuilder(
          builder: (context, constraints) {
            final hasBoundedHeight = constraints.maxHeight.isFinite;
            final compact = hasBoundedHeight && constraints.maxHeight <= 300;
            final imageHeight = hasBoundedHeight
                ? (constraints.maxHeight * (compact ? 0.58 : 0.64))
                    .clamp(110.0, constraints.maxHeight - 64)
                    .toDouble()
                : null;
            final metaHeight = hasBoundedHeight && imageHeight != null
                ? (constraints.maxHeight - imageHeight - (compact ? AppSpacing.xs : AppSpacing.sm))
                    .clamp(56.0, 220.0)
                    .toDouble()
                : null;

            return Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if (imageHeight != null)
                  SizedBox(height: imageHeight, child: _buildImage(context))
                else
                  AspectRatio(
                    aspectRatio: 4 / 5,
                    child: _buildImage(context),
                  ),
                SizedBox(height: compact ? AppSpacing.xs : AppSpacing.sm),
                Flexible(
                  child: _buildMeta(context, compact: compact),
                ),
              ],
            );
          },
        ),
      ),
    );
  }

  Widget _buildImage(BuildContext context) {
    final colorScheme = Theme.of(context).colorScheme;
    return Stack(
      children: [
        AppCachedImage(
          imageUrl: product.imageUrl,
          width: double.infinity,
          height: double.infinity,
          borderRadius: AppSpacing.borderRadiusMd,
          fit: BoxFit.cover,
        ),
        Positioned(
          top: AppSpacing.sm,
          right: AppSpacing.sm,
          child: Semantics(
            button: true,
            label: product.isSaved ? 'Убрать из сохраненных' : 'Сохранить товар',
            child: Container(
              padding: const EdgeInsets.all(AppSpacing.sm),
              decoration: BoxDecoration(
                    color: colorScheme.shadow.withValues(alpha: 0.3),
                    shape: BoxShape.circle,
              ),
              child: AnimatedHeartButton(
                isSaved: product.isSaved,
                onTap: onSave,
                size: 20,
                inactiveColor: Colors.white.withValues(alpha: 0.9),
              ),
            ),
          ),
        ),
        if (mode != PremiumCardMode.minimal)
          Positioned(
            top: AppSpacing.sm,
            left: AppSpacing.sm,
            child: Container(
              padding: const EdgeInsets.symmetric(
                horizontal: AppSpacing.xs,
                vertical: 2,
              ),
              decoration: BoxDecoration(
                color: colorScheme.shadow.withValues(alpha: 0.35),
                borderRadius: BorderRadius.circular(AppSpacing.borderRadiusSm),
              ),
              child: Text(
                mode == PremiumCardMode.runway ? 'RUNWAY PICK' : 'BUSINESS PICK',
                style: AppTypography.labelSmall.copyWith(
                  color: Colors.white.withValues(alpha: 0.9),
                  letterSpacing: 0.3,
                ),
              ),
            ),
          ),
      ],
    );
  }

  Widget _buildMeta(BuildContext context, {required bool compact}) {
    final colorScheme = Theme.of(context).colorScheme;
    return Container(
      width: double.infinity,
      clipBehavior: Clip.hardEdge,
      padding: EdgeInsets.all(compact ? AppSpacing.xs : AppSpacing.sm),
      decoration: BoxDecoration(
        color: colorScheme.surfaceContainerHighest.withValues(alpha: 0.35),
        borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
        boxShadow: AppShadows.subtle,
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        mainAxisSize: MainAxisSize.min,
        children: [
          Row(
            children: [
              Flexible(child: MarketplaceBadge(marketplace: product.marketplace)),
              if (!compact && product.rating != null) ...[
                const Spacer(),
                Icon(Iconsax.star5, size: 14, color: colorScheme.tertiary),
                const SizedBox(width: AppSpacing.xs),
                Text(
                  product.rating!.toStringAsFixed(1),
                  style: AppTypography.labelSmall.copyWith(
                    color: colorScheme.onSurface.withValues(alpha: 0.75),
                  ),
                ),
              ],
            ],
          ),
          const SizedBox(height: 4),
          if (!compact && product.brand != null && product.brand!.isNotEmpty)
            Padding(
              padding: const EdgeInsets.only(bottom: 2),
              child: Text(
                mode == PremiumCardMode.business
                    ? product.brand!.toUpperCase()
                    : product.brand!,
                style: AppTypography.labelSmall.copyWith(
                  color: colorScheme.onSurface.withValues(alpha: 0.65),
                  letterSpacing: mode == PremiumCardMode.business ? 0.35 : 0,
                ),
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
              ),
            ),
          Flexible(
            child: Text(
              product.name,
              style: AppTypography.titleMedium.copyWith(
                color: colorScheme.onSurface,
                fontWeight: mode == PremiumCardMode.runway ? FontWeight.w600 : FontWeight.w500,
              ),
              maxLines: compact ? 1 : 2,
              overflow: TextOverflow.ellipsis,
            ),
          ),
          const SizedBox(height: 4),
          Row(
            crossAxisAlignment: CrossAxisAlignment.baseline,
            textBaseline: TextBaseline.alphabetic,
            children: [
              Flexible(
                child: Text(
                  '${product.price.toStringAsFixed(0)} ₽',
                  style: AppTypography.price.copyWith(color: colorScheme.onSurface),
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
              ),
              if (product.originalPrice != null && product.originalPrice! > product.price) ...[
                const SizedBox(width: AppSpacing.sm),
                Flexible(
                  child: Text(
                    '${product.originalPrice!.toStringAsFixed(0)} ₽',
                    style: AppTypography.priceOld.copyWith(
                      color: colorScheme.onSurface.withValues(alpha: 0.5),
                    ),
                    maxLines: 1,
                    overflow: TextOverflow.ellipsis,
                  ),
                ),
              ],
            ],
          ),
        ],
      ),
    );
  }
}
