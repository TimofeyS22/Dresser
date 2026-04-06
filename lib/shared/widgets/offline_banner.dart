import 'dart:async';

import 'package:flutter/material.dart';
import 'package:iconsax/iconsax.dart';

import '../../core/services/connectivity_service.dart';
import '../../core/theme/app_typography.dart';

class OfflineBanner extends StatefulWidget {
  final Widget child;
  const OfflineBanner({super.key, required this.child});

  @override
  State<OfflineBanner> createState() => _OfflineBannerState();
}

class _OfflineBannerState extends State<OfflineBanner>
    with SingleTickerProviderStateMixin {
  late final AnimationController _slideCtrl;
  late final Animation<Offset> _slideAnim;
  StreamSubscription<bool>? _sub;
  bool _offline = false;

  @override
  void initState() {
    super.initState();
    _slideCtrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 350),
    );
    _slideAnim = Tween<Offset>(
      begin: const Offset(0, -1),
      end: Offset.zero,
    ).animate(CurvedAnimation(parent: _slideCtrl, curve: Curves.easeOutCubic));

    _offline = !ConnectivityService.instance.isOnline;
    if (_offline) _slideCtrl.value = 1.0;

    _sub = ConnectivityService.instance.onStatusChanged.listen((online) {
      if (!mounted) return;
      setState(() => _offline = !online);
      if (_offline) {
        _slideCtrl.forward();
      } else {
        Future.delayed(const Duration(seconds: 1), () {
          if (mounted && !_offline) _slideCtrl.reverse();
        });
      }
    });
  }

  @override
  void dispose() {
    _sub?.cancel();
    _slideCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final topPadding = MediaQuery.of(context).viewPadding.top;

    return Stack(
      children: [
        widget.child,
        SlideTransition(
          position: _slideAnim,
          child: Material(
            color: _offline
                ? const Color(0xFFD32F2F)
                : const Color(0xFF388E3C),
            child: SafeArea(
              bottom: false,
              child: Container(
                width: double.infinity,
                padding: EdgeInsets.only(
                  top: topPadding > 0 ? 2 : 6,
                  bottom: 8,
                  left: 16,
                  right: 16,
                ),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Icon(
                      _offline ? Iconsax.wifi_square : Iconsax.tick_circle,
                      color: Colors.white,
                      size: 16,
                    ),
                    const SizedBox(width: 8),
                    Flexible(
                      child: Text(
                        _offline ? 'Нет подключения к интернету' : 'Подключение восстановлено',
                        style: AppTypography.labelSmall.copyWith(
                          color: Colors.white,
                          fontWeight: FontWeight.w600,
                        ),
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }
}
