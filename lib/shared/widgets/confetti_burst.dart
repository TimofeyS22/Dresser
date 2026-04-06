import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../core/theme/app_colors.dart';

class ConfettiBurst extends StatefulWidget {
  final bool trigger;
  final Widget child;

  const ConfettiBurst({
    super.key,
    required this.trigger,
    required this.child,
  });

  @override
  State<ConfettiBurst> createState() => _ConfettiBurstState();
}

class _ConfettiBurstState extends State<ConfettiBurst>
    with SingleTickerProviderStateMixin {
  late final AnimationController _ctrl;
  bool _prevTrigger = false;
  final _particles = <_Particle>[];
  static final _rng = math.Random();

  static const _colors = [
    AppColors.burgundy600,
    AppColors.champagneGold400,
    AppColors.sage500,
    Color(0xFFE8D5B5),
    Color(0xFFB67B7B),
    Color(0xFF6BA895),
  ];

  @override
  void initState() {
    super.initState();
    _prevTrigger = widget.trigger;
    _ctrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1200),
    )..addListener(() => setState(() {}));
  }

  @override
  void didUpdateWidget(ConfettiBurst old) {
    super.didUpdateWidget(old);
    if (widget.trigger && !_prevTrigger) _fire();
    _prevTrigger = widget.trigger;
  }

  void _fire() {
    _particles.clear();
    for (var i = 0; i < 24; i++) {
      _particles.add(_Particle(
        angle: _rng.nextDouble() * math.pi * 2,
        speed: 80 + _rng.nextDouble() * 120,
        rotationSpeed: (_rng.nextDouble() - 0.5) * 8,
        size: 4 + _rng.nextDouble() * 6,
        color: _colors[_rng.nextInt(_colors.length)],
        isCircle: _rng.nextBool(),
      ));
    }
    _ctrl.forward(from: 0);
  }

  @override
  void dispose() {
    _ctrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Stack(
      clipBehavior: Clip.none,
      alignment: Alignment.center,
      children: [
        widget.child,
        if (_ctrl.isAnimating)
          Positioned.fill(
            child: IgnorePointer(
              child: CustomPaint(
                painter: _ConfettiPainter(
                  progress: _ctrl.value,
                  particles: _particles,
                ),
              ),
            ),
          ),
      ],
    );
  }
}

class _Particle {
  final double angle;
  final double speed;
  final double rotationSpeed;
  final double size;
  final Color color;
  final bool isCircle;

  const _Particle({
    required this.angle,
    required this.speed,
    required this.rotationSpeed,
    required this.size,
    required this.color,
    required this.isCircle,
  });
}

class _ConfettiPainter extends CustomPainter {
  final double progress;
  final List<_Particle> particles;

  _ConfettiPainter({required this.progress, required this.particles});

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final gravity = 200.0 * progress * progress;

    for (final p in particles) {
      final t = progress;
      final dx = math.cos(p.angle) * p.speed * t;
      final dy = math.sin(p.angle) * p.speed * t + gravity;
      final opacity = (1.0 - progress).clamp(0.0, 1.0);

      final paint = Paint()..color = p.color.withValues(alpha: opacity);
      final pos = center + Offset(dx, dy);

      canvas.save();
      canvas.translate(pos.dx, pos.dy);
      canvas.rotate(p.rotationSpeed * t);

      if (p.isCircle) {
        canvas.drawCircle(Offset.zero, p.size / 2, paint);
      } else {
        canvas.drawRRect(
          RRect.fromRectAndRadius(
            Rect.fromCenter(center: Offset.zero, width: p.size, height: p.size * 0.4),
            const Radius.circular(1),
          ),
          paint,
        );
      }
      canvas.restore();
    }
  }

  @override
  bool shouldRepaint(_ConfettiPainter old) => old.progress != progress;
}
