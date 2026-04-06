import 'package:flutter/material.dart';

import '../../core/theme/app_motion.dart';
import '../../core/utils/haptics.dart';

class AppTapScale extends StatefulWidget {
  final Widget child;
  final VoidCallback? onTap;
  final VoidCallback? onLongPress;
  final double pressedScale;
  final double hoverScale;
  final Duration duration;
  final bool haptic;
  final double pressedOpacity;
  final double hoverOpacity;

  const AppTapScale({
    super.key,
    required this.child,
    this.onTap,
    this.onLongPress,
    this.pressedScale = AppMotion.pressedScale,
    this.hoverScale = AppMotion.hoverScale,
    this.duration = const Duration(milliseconds: 400),
    this.haptic = true,
    this.pressedOpacity = AppMotion.pressedOpacity,
    this.hoverOpacity = AppMotion.hoverOpacity,
  });

  @override
  State<AppTapScale> createState() => _AppTapScaleState();
}

class _AppTapScaleState extends State<AppTapScale>
    with SingleTickerProviderStateMixin {
  late final AnimationController _controller;
  late Animation<double> _scaleAnim;
  late Animation<double> _opacityAnim;
  bool _hovered = false;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 80),
      reverseDuration: widget.duration,
    );
    _scaleAnim = Tween(begin: 1.0, end: widget.pressedScale).animate(
      CurvedAnimation(
        parent: _controller,
        curve: Curves.easeIn,
        reverseCurve: AppMotion.spring,
      ),
    );
    _opacityAnim = Tween(begin: 1.0, end: widget.pressedOpacity).animate(
      CurvedAnimation(
        parent: _controller,
        curve: Curves.easeIn,
        reverseCurve: AppMotion.spring,
      ),
    );
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  void _onTapDown(TapDownDetails _) {
    _controller.forward();
  }

  void _onTapCancel() {
    _controller.reverse();
  }

  void _onTapUp(TapUpDetails _) {
    _controller.reverse();
  }

  void _onTap() {
    if (widget.haptic) AppHaptics.tap();
    widget.onTap?.call();
  }

  @override
  Widget build(BuildContext context) {
    return MouseRegion(
      onEnter: (_) => setState(() => _hovered = true),
      onExit: (_) => setState(() => _hovered = false),
      child: GestureDetector(
        onTap: widget.onTap != null ? _onTap : null,
        onLongPress: widget.onLongPress,
        onTapDown: widget.onTap != null ? _onTapDown : null,
        onTapCancel: widget.onTap != null ? _onTapCancel : null,
        onTapUp: widget.onTap != null ? _onTapUp : null,
        child: AnimatedBuilder(
          animation: _controller,
          builder: (context, child) {
            final hoverScale = _hovered ? widget.hoverScale : 1.0;
            return Transform.scale(
              scale: _scaleAnim.value * hoverScale,
              child: Opacity(
                opacity: _opacityAnim.value,
                child: child,
              ),
            );
          },
          child: widget.child,
        ),
      ),
    );
  }
}
