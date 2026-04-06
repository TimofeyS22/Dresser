import 'package:flutter/material.dart';
import 'package:flutter_bloc/flutter_bloc.dart';
import 'package:go_router/go_router.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:iconsax/iconsax.dart';
import 'package:intl/intl.dart';
import 'package:share_plus/share_plus.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';
import '../../../../core/utils/haptics.dart';
import '../../../../shared/models/outfit_model.dart';
import '../../../../shared/widgets/app_cached_image.dart';
import '../../../../shared/widgets/app_entrance.dart';
import '../../../../shared/widgets/app_screen_state.dart';
import '../../../../shared/widgets/app_tap_scale.dart';
import '../../../../shared/widgets/skeleton_loader.dart';
import '../bloc/today_bloc.dart';

class TodayPage extends StatelessWidget {
  const TodayPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Theme.of(context).colorScheme.surface,
      body: SafeArea(
        child: BlocBuilder<TodayBloc, TodayState>(
          builder: (context, state) => switch (state) {
            TodayInitial() || TodayLoading() => const _LoadingView(),
            TodayLoaded() => _OutfitView(state: state),
            TodayEmpty() => _EmptyView(state: state),
            TodayError() => _ErrorView(state: state),
            TodayExhausted() => const _ExhaustedView(),
            TodayConfirmed() => _ConfirmedView(state: state),
          },
        ),
      ),
    );
  }
}

// ---------------------------------------------------------------------------
// Context bar
// ---------------------------------------------------------------------------
class _ContextBar extends StatelessWidget {
  final String? temperature;

  const _ContextBar({this.temperature});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final now = DateTime.now();
    final dateFmt = DateFormat('EEE, d MMM', 'ru').format(now);

    return Padding(
      padding: const EdgeInsets.symmetric(
        horizontal: AppSpacing.screenPadding,
        vertical: AppSpacing.sm,
      ),
      child: Row(
        children: [
          AppTapScale(
            onTap: () => context.push('/settings'),
            child: Container(
              width: 32,
              height: 32,
              decoration: BoxDecoration(
                color: scheme.surfaceContainerHighest,
                shape: BoxShape.circle,
              ),
              child: Icon(Iconsax.user, size: 16, color: scheme.onSurface),
            ),
          ),
          const Spacer(),
          Text(
            dateFmt,
            style: AppTypography.bodySmall.copyWith(
              color: scheme.onSurface.withValues(alpha: 0.6),
            ),
          ),
          if (temperature != null) ...[
            const SizedBox(width: 12),
            Text(
              temperature!,
              style: AppTypography.bodySmall.copyWith(
                color: scheme.onSurface,
                fontWeight: FontWeight.w600,
              ),
            ),
          ],
        ],
      ),
    );
  }
}

// ---------------------------------------------------------------------------
// Loading
// ---------------------------------------------------------------------------
class _LoadingView extends StatelessWidget {
  const _LoadingView();

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        const _ContextBar(),
        Expanded(
          child: Padding(
            padding: AppSpacing.screenH,
            child: SkeletonLoader(
              borderRadius: AppSpacing.borderRadiusLg,
            ),
          ),
        ),
        const SizedBox(height: 120),
      ],
    );
  }
}

// ---------------------------------------------------------------------------
// Empty wardrobe
// ---------------------------------------------------------------------------
class _EmptyView extends StatelessWidget {
  final TodayEmpty state;
  const _EmptyView({required this.state});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Column(
      children: [
        const _ContextBar(),
        Expanded(
          child: Center(
            child: Padding(
              padding: AppSpacing.screenAll,
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Container(
                    width: 68,
                    height: 68,
                    decoration: BoxDecoration(
                      color: scheme.surfaceContainerHighest,
                      borderRadius:
                          BorderRadius.circular(AppSpacing.borderRadiusLg),
                    ),
                    child: Icon(Iconsax.archive_1,
                        size: 32,
                        color: scheme.onSurface.withValues(alpha: 0.6)),
                  ),
                  AppSpacing.vLg,
                  Text(
                    state.itemsNeeded > 0
                        ? 'Add ${state.itemsNeeded} more items to unlock your first outfit.'
                        : 'Add items to your closet to get started.',
                    textAlign: TextAlign.center,
                    style: AppTypography.bodyLarge.copyWith(
                      color: scheme.onSurface.withValues(alpha: 0.7),
                    ),
                  ),
                  AppSpacing.vLg,
                  FilledButton.icon(
                    onPressed: () => context.push('/closet-capture'),
                    icon: const Icon(Iconsax.camera),
                    label: const Text('Open camera'),
                  ),
                ],
              ),
            ),
          ),
        ),
      ],
    );
  }
}

// ---------------------------------------------------------------------------
// Error
// ---------------------------------------------------------------------------
class _ErrorView extends StatelessWidget {
  final TodayError state;
  const _ErrorView({required this.state});

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        const _ContextBar(),
        Expanded(
          child: AppScreenState(
            type: ScreenStateType.error,
            title: 'Something went wrong.',
            message: state.message,
            actionLabel: 'Retry',
            onAction: () =>
                context.read<TodayBloc>().add(const LoadToday()),
          ),
        ),
      ],
    );
  }
}

// ---------------------------------------------------------------------------
// All rejected
// ---------------------------------------------------------------------------
class _ExhaustedView extends StatelessWidget {
  const _ExhaustedView();

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Column(
      children: [
        const _ContextBar(),
        Expanded(
          child: Center(
            child: Padding(
              padding: AppSpacing.screenAll,
              child: Text(
                'No more options for today.',
                textAlign: TextAlign.center,
                style: AppTypography.bodyLarge.copyWith(
                  color: scheme.onSurface.withValues(alpha: 0.6),
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }
}

// ---------------------------------------------------------------------------
// Confirmed
// ---------------------------------------------------------------------------
class _ConfirmedView extends StatelessWidget {
  final TodayConfirmed state;
  const _ConfirmedView({required this.state});

  void _share() {
    final items = state.outfit.outfit.items
        .where((i) => i.name != null)
        .map((i) => i.name!)
        .join(' · ');
    final text = '$items\n\n'
        '${state.outfit.explanation}\n\n'
        '— via Dresser';
    Share.share(text);
  }

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Column(
      children: [
        _ContextBar(temperature: state.weather.temperatureFormatted),
        Expanded(
          child: Center(
            child: AppEntrance(
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  Icon(Iconsax.tick_circle5, size: 48, color: scheme.onSurface),
                  AppSpacing.vLg,
                  Text(
                    "You're wearing this today.",
                    style: AppTypography.bodyMedium.copyWith(
                      color: scheme.onSurface.withValues(alpha: 0.6),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
        Padding(
          padding: const EdgeInsets.only(
            left: AppSpacing.screenPadding,
            right: AppSpacing.screenPadding,
            bottom: AppSpacing.xl,
          ),
          child: Align(
            alignment: Alignment.centerRight,
            child: AppTapScale(
              onTap: _share,
              child: Text(
                'Share',
                style: AppTypography.bodySmall.copyWith(
                  color: scheme.onSurface.withValues(alpha: 0.4),
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }
}

// ---------------------------------------------------------------------------
// Main outfit view
// ---------------------------------------------------------------------------
class _OutfitView extends StatelessWidget {
  final TodayLoaded state;
  const _OutfitView({required this.state});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final dailyOutfit = state.current;
    final outfit = dailyOutfit.outfit;
    final items = outfit.items;

    return Column(
      children: [
        _ContextBar(temperature: state.weather.temperatureFormatted),

        Expanded(
          child: Padding(
            padding: AppSpacing.screenH,
            child: AppEntrance(
              delay: Duration.zero,
              child: _OutfitImageGrid(items: items),
            ),
          ),
        ),

        const SizedBox(height: 16),

        // Item names — tap to reject a specific item
        AppEntrance(
          delay: const Duration(milliseconds: 80),
          child: Padding(
            padding: AppSpacing.screenH,
            child: Wrap(
              alignment: WrapAlignment.center,
              spacing: 6,
              runSpacing: 6,
              children: [
                for (final item in items)
                  if (item.name != null && item.name!.isNotEmpty)
                    AppTapScale(
                      onTap: () {
                        AppHaptics.select();
                        context.read<TodayBloc>().add(
                              SwapItem(
                                signalKey: outfit.signalKey,
                                itemId: item.id,
                              ),
                            );
                        ScaffoldMessenger.of(context).showSnackBar(
                          SnackBar(
                            content: Text('Not ${item.name}. Noted.'),
                            duration: const Duration(seconds: 2),
                            behavior: SnackBarBehavior.floating,
                          ),
                        );
                      },
                      child: Container(
                        padding: const EdgeInsets.symmetric(
                            horizontal: 10, vertical: 4),
                        decoration: BoxDecoration(
                          color: scheme.surfaceContainerHighest
                              .withValues(alpha: 0.5),
                          borderRadius: BorderRadius.circular(
                              AppSpacing.borderRadiusFull),
                        ),
                        child: Text(
                          item.name!,
                          style: AppTypography.bodySmall.copyWith(
                            color: scheme.onSurface.withValues(alpha: 0.6),
                            letterSpacing: 0.3,
                          ),
                        ),
                      ),
                    ),
              ],
            ),
          ),
        ),

        const SizedBox(height: 8),

        // Explanation from backend
        if (dailyOutfit.explanation.isNotEmpty)
          AppEntrance(
            delay: const Duration(milliseconds: 160),
            child: Padding(
              padding: AppSpacing.screenH,
              child: Text(
                dailyOutfit.explanation,
                textAlign: TextAlign.center,
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
                style: GoogleFonts.playfairDisplay(
                  fontStyle: FontStyle.italic,
                  fontSize: 14,
                  color: scheme.onSurface.withValues(alpha: 0.7),
                  height: 1.6,
                ),
              ),
            ),
          ),

        const SizedBox(height: 8),

        // Page dots
        if (state.totalOutfits > 1)
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: List.generate(state.totalOutfits, (i) {
              final isActive = i == state.currentIndex;
              return AnimatedContainer(
                duration: AppMotion.quick,
                margin: const EdgeInsets.symmetric(horizontal: 3),
                width: isActive ? 8 : 6,
                height: isActive ? 8 : 6,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: isActive
                      ? AppColors.champagneGold400
                      : scheme.onSurface.withValues(alpha: 0.15),
                ),
              );
            }),
          ),

        const SizedBox(height: 16),

        // Action bar
        Padding(
          padding: const EdgeInsets.only(
            left: AppSpacing.screenPadding,
            right: AppSpacing.screenPadding,
            bottom: AppSpacing.lg,
          ),
          child: Row(
            children: [
              Expanded(
                flex: 2,
                child: AppTapScale(
                  onTap: () {
                    AppHaptics.tap();
                    context
                        .read<TodayBloc>()
                        .add(RejectOutfit(outfit.signalKey));
                  },
                  child: Container(
                    height: 48,
                    decoration: BoxDecoration(
                      border: Border.all(
                          color: scheme.onSurface.withValues(alpha: 0.15)),
                      borderRadius:
                          BorderRadius.circular(AppSpacing.borderRadiusMd),
                    ),
                    alignment: Alignment.center,
                    child: Text(
                      'Not this',
                      style: AppTypography.bodyMedium.copyWith(
                        color: scheme.onSurface.withValues(alpha: 0.6),
                        fontWeight: FontWeight.w500,
                      ),
                    ),
                  ),
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                flex: 3,
                child: AppTapScale(
                  onTap: () {
                    AppHaptics.confirm();
                    context
                        .read<TodayBloc>()
                        .add(ConfirmOutfit(outfit.signalKey));
                  },
                  child: Container(
                    height: 48,
                    decoration: BoxDecoration(
                      color: scheme.onSurface,
                      borderRadius:
                          BorderRadius.circular(AppSpacing.borderRadiusMd),
                    ),
                    alignment: Alignment.center,
                    child: Text(
                      'Wearing this',
                      style: AppTypography.bodyMedium.copyWith(
                        color: scheme.surface,
                        fontWeight: FontWeight.w600,
                      ),
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}

// ---------------------------------------------------------------------------
// Image grid
// ---------------------------------------------------------------------------
class _OutfitImageGrid extends StatelessWidget {
  final List<OutfitItemModel> items;
  const _OutfitImageGrid({required this.items});

  @override
  Widget build(BuildContext context) {
    if (items.isEmpty) {
      return Container(
        decoration: BoxDecoration(
          color: Theme.of(context).colorScheme.surfaceContainerHighest,
          borderRadius: BorderRadius.circular(AppSpacing.borderRadiusLg),
        ),
      );
    }

    if (items.length <= 2) {
      return ClipRRect(
        borderRadius: BorderRadius.circular(AppSpacing.borderRadiusLg),
        child: Stack(
          fit: StackFit.expand,
          children: [
            AppCachedImage(imageUrl: items.first.imageUrl),
            if (items.length == 2)
              Positioned(
                right: 8,
                bottom: 8,
                width: 80,
                height: 80,
                child: ClipRRect(
                  borderRadius:
                      BorderRadius.circular(AppSpacing.borderRadiusMd),
                  child: AppCachedImage(imageUrl: items[1].imageUrl),
                ),
              ),
          ],
        ),
      );
    }

    if (items.length == 3) {
      return ClipRRect(
        borderRadius: BorderRadius.circular(AppSpacing.borderRadiusLg),
        child: Column(
          children: [
            Expanded(
              flex: 3,
              child: AppCachedImage(imageUrl: items[0].imageUrl),
            ),
            const SizedBox(height: 2),
            Expanded(
              flex: 2,
              child: Row(
                children: [
                  Expanded(
                      child: AppCachedImage(imageUrl: items[1].imageUrl)),
                  const SizedBox(width: 2),
                  Expanded(
                      child: AppCachedImage(imageUrl: items[2].imageUrl)),
                ],
              ),
            ),
          ],
        ),
      );
    }

    return ClipRRect(
      borderRadius: BorderRadius.circular(AppSpacing.borderRadiusLg),
      child: Row(
        children: [
          Expanded(
            child: Column(
              children: [
                Expanded(
                    child: AppCachedImage(imageUrl: items[0].imageUrl)),
                const SizedBox(height: 2),
                Expanded(
                    child: AppCachedImage(imageUrl: items[2].imageUrl)),
              ],
            ),
          ),
          const SizedBox(width: 2),
          Expanded(
            child: Column(
              children: [
                Expanded(
                    child: AppCachedImage(imageUrl: items[1].imageUrl)),
                const SizedBox(height: 2),
                Expanded(
                  child: items.length > 3
                      ? AppCachedImage(imageUrl: items[3].imageUrl)
                      : Container(
                          color: Theme.of(context)
                              .colorScheme
                              .surfaceContainerHighest),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
