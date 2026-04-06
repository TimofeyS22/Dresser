import 'dart:async';

import 'package:flutter/material.dart';
import 'package:iconsax/iconsax.dart';

import '../../core/services/connectivity_service.dart';
import '../../core/theme/app_colors.dart';
import '../../core/theme/app_spacing.dart';
import '../../core/theme/app_typography.dart';

class OfflineScreen extends StatefulWidget {
  final Widget child;
  const OfflineScreen({super.key, required this.child});

  @override
  State<OfflineScreen> createState() => _OfflineScreenState();
}

class _OfflineScreenState extends State<OfflineScreen>
    with SingleTickerProviderStateMixin {
  StreamSubscription<bool>? _sub;
  bool _offline = false;
  late final AnimationController _fadeCtrl;
  late final Animation<double> _fade;

  @override
  void initState() {
    super.initState();
    _fadeCtrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 300),
    );
    _fade = CurvedAnimation(parent: _fadeCtrl, curve: Curves.easeInOut);
    _offline = !ConnectivityService.instance.isOnline;
    if (_offline) _fadeCtrl.value = 1.0;

    _sub = ConnectivityService.instance.onStatusChanged.listen((online) {
      if (!mounted) return;
      setState(() => _offline = !online);
      if (_offline) {
        _fadeCtrl.forward();
      } else {
        _fadeCtrl.reverse();
      }
    });
  }

  @override
  void dispose() {
    _sub?.cancel();
    _fadeCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Stack(
      children: [
        widget.child,
        if (_offline)
          FadeTransition(
            opacity: _fade,
            child: const _OfflineOverlay(),
          ),
      ],
    );
  }
}

class _OfflineOverlay extends StatelessWidget {
  const _OfflineOverlay();

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;

    return Material(
      color: scheme.surface,
      child: SafeArea(
        child: Center(
          child: Padding(
            padding: AppSpacing.screenAll,
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Container(
                  width: 80,
                  height: 80,
                  decoration: BoxDecoration(
                    color: scheme.surfaceContainerHighest,
                    borderRadius: BorderRadius.circular(24),
                  ),
                  child: Icon(
                    Iconsax.wifi_square,
                    size: 36,
                    color: AppColors.burgundy600.withValues(alpha: 0.7),
                  ),
                ),
                const SizedBox(height: AppSpacing.lg),
                Text(
                  'Нет подключения к интернету',
                  textAlign: TextAlign.center,
                  style: AppTypography.headlineSmall.copyWith(
                    color: scheme.onSurface,
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: AppSpacing.sm),
                Text(
                  'Проверьте соединение Wi-Fi или\nмобильную сеть и попробуйте снова',
                  textAlign: TextAlign.center,
                  style: AppTypography.bodyMedium.copyWith(
                    color: scheme.onSurface.withValues(alpha: 0.6),
                    height: 1.5,
                  ),
                ),
                const SizedBox(height: AppSpacing.lg + AppSpacing.md),
                FilledButton.icon(
                  onPressed: () async {
                    await ConnectivityService.instance.init();
                  },
                  icon: const Icon(Iconsax.refresh, size: 18),
                  label: const Text('Повторить'),
                  style: FilledButton.styleFrom(
                    backgroundColor: AppColors.burgundy600,
                    foregroundColor: Colors.white,
                    padding: const EdgeInsets.symmetric(
                      horizontal: 32,
                      vertical: 14,
                    ),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(
                        AppSpacing.borderRadiusMd,
                      ),
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
