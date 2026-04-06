import 'dart:math' as math;

import 'package:flutter/material.dart';

import '../../core/theme/app_colors.dart';
import '../../core/theme/app_motion.dart';
import '../../core/theme/app_spacing.dart';
import '../../core/theme/app_typography.dart';

class EmptyStateIllustration extends StatefulWidget {
  final EmptyStateType type;
  final String title;
  final String? message;
  final String? actionLabel;
  final VoidCallback? onAction;

  const EmptyStateIllustration({
    super.key,
    required this.type,
    required this.title,
    this.message,
    this.actionLabel,
    this.onAction,
  });

  @override
  State<EmptyStateIllustration> createState() => _EmptyStateIllustrationState();
}

enum EmptyStateType { empty, error, noResults, noConnection, success }

class _EmptyStateIllustrationState extends State<EmptyStateIllustration>
    with TickerProviderStateMixin {
  late final AnimationController _breatheCtrl;
  late final AnimationController _enterCtrl;
  late final AnimationController _floatCtrl;
  late final Animation<double> _enterFade;
  late final Animation<double> _enterScale;

  @override
  void initState() {
    super.initState();
    _breatheCtrl = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 4),
    )..repeat(reverse: true);
    _floatCtrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 5500),
    )..repeat(reverse: true);
    _enterCtrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1000),
    )..forward();
    _enterFade = CurvedAnimation(
      parent: _enterCtrl,
      curve: const Interval(0.0, 0.5, curve: Curves.easeOut),
    );
    _enterScale = Tween<double>(begin: 0.75, end: 1.0).animate(
      CurvedAnimation(
        parent: _enterCtrl,
        curve: const Interval(0.0, 0.8, curve: AppMotion.springDramatic),
      ),
    );
  }

  @override
  void dispose() {
    _breatheCtrl.dispose();
    _floatCtrl.dispose();
    _enterCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return FadeTransition(
      opacity: _enterFade,
      child: ScaleTransition(
        scale: _enterScale,
        child: Padding(
          padding: AppSpacing.screenAll,
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              AnimatedBuilder(
                animation: Listenable.merge([_breatheCtrl, _floatCtrl]),
                builder: (context, child) {
                  final floatY = math.sin(_floatCtrl.value * math.pi) * 4;
                  return Transform.translate(
                    offset: Offset(0, floatY),
                    child: CustomPaint(
                      size: const Size(220, 220),
                      painter: _IllustrationPainter(
                        type: widget.type,
                        breathe: _breatheCtrl.value,
                        floatPhase: _floatCtrl.value,
                        primary: AppColors.burgundy600,
                        accent: AppColors.champagneGold400,
                        surface: isDark ? const Color(0xFF111215) : AppColors.surface,
                        onSurface: scheme.onSurface,
                        isDark: isDark,
                      ),
                    ),
                  );
                },
              ),
              const SizedBox(height: 36),
              Text(
                widget.title,
                style: AppTypography.headlineSmall.copyWith(
                  color: scheme.onSurface,
                  fontWeight: FontWeight.w600,
                ),
                textAlign: TextAlign.center,
              ),
              if (widget.message != null) ...[
                const SizedBox(height: 10),
                Text(
                  widget.message!,
                  style: AppTypography.bodyMedium.copyWith(
                    color: scheme.onSurface.withValues(alpha: 0.5),
                    height: 1.5,
                  ),
                  textAlign: TextAlign.center,
                ),
              ],
              if (widget.actionLabel != null && widget.onAction != null) ...[
                const SizedBox(height: 28),
                FilledButton(
                  onPressed: widget.onAction,
                  style: FilledButton.styleFrom(
                    backgroundColor: AppColors.burgundy600,
                    foregroundColor: Colors.white,
                    minimumSize: const Size(160, 48),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(14),
                    ),
                  ),
                  child: Text(widget.actionLabel!),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}

class _IllustrationPainter extends CustomPainter {
  final EmptyStateType type;
  final double breathe;
  final double floatPhase;
  final Color primary;
  final Color accent;
  final Color surface;
  final Color onSurface;
  final bool isDark;

  _IllustrationPainter({
    required this.type,
    required this.breathe,
    required this.floatPhase,
    required this.primary,
    required this.accent,
    required this.surface,
    required this.onSurface,
    required this.isDark,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);

    _drawOrbitalSystem(canvas, center, size);

    switch (type) {
      case EmptyStateType.empty:
        _drawHanger(canvas, center, size);
      case EmptyStateType.error:
        _drawBrokenThread(canvas, center, size);
      case EmptyStateType.noResults:
        _drawEmptyMagnifier(canvas, center, size);
      case EmptyStateType.noConnection:
        _drawDisconnectedThread(canvas, center, size);
      case EmptyStateType.success:
        _drawCheckmark(canvas, center, size);
    }
  }

  void _drawOrbitalSystem(Canvas canvas, Offset center, Size size) {
    // Breathing glow background
    final glowR = 70.0 + breathe * 12;
    canvas.drawCircle(
      center,
      glowR,
      Paint()
        ..color = primary.withValues(alpha: isDark ? 0.06 : 0.04)
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 20),
    );

    // 4 orbital rings with different speeds and dash patterns
    for (var i = 0; i < 4; i++) {
      final radius = 45.0 + i * 22 + breathe * 4;
      final alpha = (0.08 - i * 0.015).clamp(0.02, 0.1);
      final color = [primary, accent, onSurface, primary][i];
      final speed = [1.0, -0.7, 0.4, -0.3][i];
      final rotation = floatPhase * math.pi * 2 * speed;

      canvas.save();
      canvas.translate(center.dx, center.dy);
      canvas.rotate(rotation);

      final dashCount = 6 + i * 2;
      final dashArc = math.pi * 2 / dashCount * 0.6;
      for (var d = 0; d < dashCount; d++) {
        final startAngle = d * (math.pi * 2 / dashCount);
        canvas.drawArc(
          Rect.fromCircle(center: Offset.zero, radius: radius),
          startAngle,
          dashArc,
          false,
          Paint()
            ..color = color.withValues(alpha: alpha)
            ..style = PaintingStyle.stroke
            ..strokeWidth = 0.7
            ..strokeCap = StrokeCap.round,
        );
      }
      canvas.restore();
    }

    // Floating particles
    final particleColors = [primary, accent, onSurface.withValues(alpha: 0.2)];
    for (var i = 0; i < 5; i++) {
      final angle = (breathe * math.pi * 0.5) + i * (math.pi * 2 / 5);
      final r = 55.0 + breathe * 8 + i * 6;
      final particleSize = 1.5 + math.sin(floatPhase * math.pi + i) * 0.5;
      canvas.drawCircle(
        Offset(
          center.dx + r * math.cos(angle + floatPhase * math.pi * 0.3),
          center.dy + r * math.sin(angle + floatPhase * math.pi * 0.3),
        ),
        particleSize,
        Paint()..color = particleColors[i % 3].withValues(alpha: 0.3 + breathe * 0.2),
      );
    }
  }

  void _drawHanger(Canvas canvas, Offset center, Size size) {
    final sway = math.sin(breathe * math.pi) * 4;
    final hookY = center.dy - 25;

    // Hook curve
    final hookPath = Path()
      ..moveTo(center.dx, hookY - 38)
      ..cubicTo(
        center.dx + 16 + sway, hookY - 38,
        center.dx + 12 + sway, hookY - 18,
        center.dx + sway * 0.5, hookY - 12,
      );
    canvas.drawPath(
      hookPath,
      Paint()
        ..color = accent
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2.2
        ..strokeCap = StrokeCap.round,
    );

    // Hanger body — triangular with rounded joins
    final hangerPath = Path()
      ..moveTo(center.dx - 42 + sway, hookY + 22)
      ..lineTo(center.dx + sway * 0.5, hookY - 8)
      ..lineTo(center.dx + 42 + sway, hookY + 22);
    canvas.drawPath(
      hangerPath,
      Paint()
        ..color = onSurface.withValues(alpha: 0.25)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.8
        ..strokeCap = StrokeCap.round
        ..strokeJoin = StrokeJoin.round,
    );

    // Garment silhouette hanging from hanger
    final garmentPath = Path()
      ..moveTo(center.dx - 30 + sway, hookY + 22)
      ..cubicTo(
        center.dx - 28 + sway, hookY + 50,
        center.dx + 28 + sway, hookY + 50,
        center.dx + 30 + sway, hookY + 22,
      );
    canvas.drawPath(
      garmentPath,
      Paint()
        ..color = primary.withValues(alpha: 0.08 + breathe * 0.04)
        ..style = PaintingStyle.fill,
    );
    canvas.drawPath(
      garmentPath,
      Paint()
        ..color = primary.withValues(alpha: 0.12)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 0.8,
    );
  }

  void _drawBrokenThread(Canvas canvas, Offset center, Size size) {
    final wave = math.sin(breathe * math.pi) * 5;

    // Left thread fragment
    final left = Path()
      ..moveTo(center.dx - 35, center.dy - 35)
      ..cubicTo(
        center.dx - 15, center.dy - 15 + wave,
        center.dx - 8, center.dy - 5,
        center.dx - 4, center.dy + 2,
      );
    canvas.drawPath(left, Paint()
      ..color = primary.withValues(alpha: 0.5)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2.0
      ..strokeCap = StrokeCap.round);

    // Right thread fragment
    final right = Path()
      ..moveTo(center.dx + 4, center.dy + 10)
      ..cubicTo(
        center.dx + 10, center.dy + 22 - wave,
        center.dx + 25, center.dy + 28,
        center.dx + 40, center.dy + 32,
      );
    canvas.drawPath(right, Paint()
      ..color = accent.withValues(alpha: 0.5)
      ..style = PaintingStyle.stroke
      ..strokeWidth = 2.0
      ..strokeCap = StrokeCap.round);

    // Break point glow
    canvas.drawCircle(
      Offset(center.dx, center.dy + 6),
      6 + breathe * 3,
      Paint()
        ..color = primary.withValues(alpha: 0.08 + breathe * 0.06)
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 8),
    );
    canvas.drawCircle(
      Offset(center.dx, center.dy + 6),
      2.5,
      Paint()..color = primary.withValues(alpha: 0.3),
    );

    // Scatter particles from break point
    for (var i = 0; i < 4; i++) {
      final angle = i * math.pi / 2 + breathe * math.pi * 0.5;
      final dist = 10.0 + breathe * 8;
      canvas.drawCircle(
        Offset(
          center.dx + dist * math.cos(angle),
          center.dy + 6 + dist * math.sin(angle),
        ),
        1.2,
        Paint()..color = accent.withValues(alpha: 0.25),
      );
    }
  }

  void _drawEmptyMagnifier(Canvas canvas, Offset center, Size size) {
    final sway = math.sin(breathe * math.pi) * 4;
    final lensCenter = Offset(center.dx - 6 + sway, center.dy - 12);

    // Lens glow
    canvas.drawCircle(
      lensCenter,
      32,
      Paint()
        ..color = primary.withValues(alpha: 0.04)
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 12),
    );

    // Lens ring
    canvas.drawCircle(
      lensCenter,
      28,
      Paint()
        ..color = onSurface.withValues(alpha: 0.15)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2.2,
    );

    // Handle
    canvas.drawLine(
      Offset(lensCenter.dx + 18, lensCenter.dy + 18),
      Offset(center.dx + 32 + sway, center.dy + 30),
      Paint()
        ..color = accent.withValues(alpha: 0.45)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 3.0
        ..strokeCap = StrokeCap.round,
    );

    // Empty search lines inside lens
    for (var i = 0; i < 3; i++) {
      final dx = -10.0 + i * 10.0;
      final lineAlpha = 0.12 + breathe * 0.06;
      canvas.drawLine(
        Offset(lensCenter.dx + dx, lensCenter.dy - 8),
        Offset(lensCenter.dx + dx, lensCenter.dy + 2),
        Paint()
          ..color = primary.withValues(alpha: lineAlpha)
          ..strokeWidth = 1.5
          ..strokeCap = StrokeCap.round,
      );
    }

    // Sparkle on lens
    final sparkleAngle = floatPhase * math.pi * 2;
    canvas.drawCircle(
      Offset(lensCenter.dx + 15 * math.cos(sparkleAngle), lensCenter.dy + 15 * math.sin(sparkleAngle)),
      1.5,
      Paint()..color = accent.withValues(alpha: 0.4 + breathe * 0.3),
    );
  }

  void _drawDisconnectedThread(Canvas canvas, Offset center, Size size) {
    final wave = math.sin(breathe * math.pi) * 6;

    for (var i = 0; i < 3; i++) {
      final y = center.dy - 22 + i * 18.0;
      final alpha = 0.18 + (2 - i) * 0.08;

      // Left segment
      final leftEnd = center.dx - 8 + wave * (0.5 + i * 0.2);
      canvas.drawLine(
        Offset(center.dx - 30 + wave, y),
        Offset(leftEnd, y),
        Paint()
          ..color = onSurface.withValues(alpha: alpha)
          ..strokeWidth = 1.8
          ..strokeCap = StrokeCap.round,
      );

      // Right segment — offset
      final rightStart = center.dx + 8 - wave * (0.5 + i * 0.2);
      canvas.drawLine(
        Offset(rightStart, y + 4),
        Offset(center.dx + 30 - wave, y + 4),
        Paint()
          ..color = primary.withValues(alpha: alpha)
          ..strokeWidth = 1.8
          ..strokeCap = StrokeCap.round,
      );

      // Gap spark
      if (breathe > 0.4) {
        canvas.drawCircle(
          Offset(center.dx, y + 2),
          1.0,
          Paint()..color = accent.withValues(alpha: (breathe - 0.4) * 0.5),
        );
      }
    }
  }

  void _drawCheckmark(Canvas canvas, Offset center, Size size) {
    final scale = 0.9 + breathe * 0.1;
    final r = 38.0 * scale;

    // Glow behind circle
    canvas.drawCircle(
      center,
      r + 8,
      Paint()
        ..color = primary.withValues(alpha: 0.1 + breathe * 0.05)
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 16),
    );

    // Gradient circle
    canvas.drawCircle(
      center,
      r,
      Paint()
        ..shader = LinearGradient(
          colors: [primary, accent],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ).createShader(Rect.fromCircle(center: center, radius: r)),
    );

    // Checkmark
    final check = Path()
      ..moveTo(center.dx - 15, center.dy + 1)
      ..lineTo(center.dx - 4, center.dy + 12)
      ..lineTo(center.dx + 16, center.dy - 9);
    canvas.drawPath(
      check,
      Paint()
        ..color = surface
        ..style = PaintingStyle.stroke
        ..strokeWidth = 3.2
        ..strokeCap = StrokeCap.round
        ..strokeJoin = StrokeJoin.round,
    );

    // Celebration particles around checkmark
    for (var i = 0; i < 6; i++) {
      final angle = i * math.pi / 3 + breathe * math.pi * 0.4;
      final dist = r + 12 + breathe * 8;
      final particleColor = i.isEven ? primary : accent;
      canvas.drawCircle(
        Offset(center.dx + dist * math.cos(angle), center.dy + dist * math.sin(angle)),
        1.8,
        Paint()..color = particleColor.withValues(alpha: 0.3 + breathe * 0.2),
      );
    }
  }

  @override
  bool shouldRepaint(_IllustrationPainter old) =>
      old.breathe != breathe || old.floatPhase != floatPhase;
}
