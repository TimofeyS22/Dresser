import 'dart:math' as math;

import 'package:flutter/material.dart';

class NoiseTexture extends StatelessWidget {
  final Widget child;
  final double opacity;
  final int seed;

  const NoiseTexture({
    super.key,
    required this.child,
    this.opacity = 0.025,
    this.seed = 42,
  });

  @override
  Widget build(BuildContext context) {
    return Stack(
      children: [
        child,
        Positioned.fill(
          child: IgnorePointer(
            child: CustomPaint(
              painter: _NoisePainter(opacity: opacity, seed: seed),
            ),
          ),
        ),
      ],
    );
  }
}

class _NoisePainter extends CustomPainter {
  final double opacity;
  final int seed;

  _NoisePainter({required this.opacity, required this.seed});

  @override
  void paint(Canvas canvas, Size size) {
    final rng = math.Random(seed);
    final step = 4.0;
    final paint = Paint()..style = PaintingStyle.fill;

    for (var x = 0.0; x < size.width; x += step) {
      for (var y = 0.0; y < size.height; y += step) {
        final v = rng.nextDouble();
        if (v > 0.5) {
          paint.color = Colors.white.withValues(alpha: opacity * (v - 0.5) * 2);
        } else {
          paint.color = Colors.black.withValues(alpha: opacity * (0.5 - v) * 2);
        }
        canvas.drawRect(Rect.fromLTWH(x, y, step, step), paint);
      }
    }
  }

  @override
  bool shouldRepaint(_NoisePainter old) =>
      old.opacity != opacity || old.seed != seed;
}

class FabricSurface extends StatelessWidget {
  final Widget child;
  final Color? tintColor;
  final double grainIntensity;

  const FabricSurface({
    super.key,
    required this.child,
    this.tintColor,
    this.grainIntensity = 0.02,
  });

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final tint = tintColor ??
        (isDark
            ? Colors.white.withValues(alpha: 0.02)
            : Colors.black.withValues(alpha: 0.01));

    return Stack(
      children: [
        child,
        Positioned.fill(
          child: IgnorePointer(
            child: CustomPaint(
              painter: _FabricPainter(
                tint: tint,
                intensity: grainIntensity,
                isDark: isDark,
              ),
            ),
          ),
        ),
      ],
    );
  }
}

class _FabricPainter extends CustomPainter {
  final Color tint;
  final double intensity;
  final bool isDark;

  _FabricPainter({
    required this.tint,
    required this.intensity,
    required this.isDark,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final rng = math.Random(17);
    final paint = Paint()
      ..color = tint
      ..strokeWidth = 0.3;

    final spacing = 3.0;
    for (var y = 0.0; y < size.height; y += spacing) {
      if (rng.nextDouble() > 0.6) {
        final x1 = rng.nextDouble() * size.width * 0.3;
        final x2 = x1 + rng.nextDouble() * size.width * 0.15;
        canvas.drawLine(
          Offset(x1, y),
          Offset(x2, y + (rng.nextDouble() - 0.5) * 0.5),
          paint,
        );
      }
    }
  }

  @override
  bool shouldRepaint(_FabricPainter old) => false;
}

class EditorialDivider extends StatelessWidget {
  final double height;

  const EditorialDivider({super.key, this.height = 1});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return Container(
      height: height,
      margin: const EdgeInsets.symmetric(horizontal: 40, vertical: 16),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: [
            scheme.outline.withValues(alpha: 0),
            scheme.outline.withValues(alpha: 0.15),
            scheme.outline.withValues(alpha: 0),
          ],
        ),
      ),
    );
  }
}
