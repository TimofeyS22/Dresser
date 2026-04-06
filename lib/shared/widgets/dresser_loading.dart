import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../core/theme/app_colors.dart';
import '../../core/theme/app_typography.dart';

class DresserLoading extends StatefulWidget {
  final double size;
  final bool showLabel;

  const DresserLoading({super.key, this.size = 48, this.showLabel = false});

  @override
  State<DresserLoading> createState() => _DresserLoadingState();
}

class _DresserLoadingState extends State<DresserLoading>
    with TickerProviderStateMixin {
  late final AnimationController _spinCtrl;
  late final AnimationController _breatheCtrl;
  late final AnimationController _shimmerCtrl;

  @override
  void initState() {
    super.initState();
    _spinCtrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 2400),
    )..repeat();
    _breatheCtrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 3200),
    )..repeat(reverse: true);
    _shimmerCtrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 2000),
    )..repeat();
  }

  @override
  void dispose() {
    _spinCtrl.dispose();
    _breatheCtrl.dispose();
    _shimmerCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        AnimatedBuilder(
          animation: Listenable.merge([_spinCtrl, _breatheCtrl]),
          builder: (context, child) {
            return CustomPaint(
              size: Size.square(widget.size),
              painter: _BrandLoadingPainter(
                spin: _spinCtrl.value,
                breathe: _breatheCtrl.value,
                primary: AppColors.burgundy600,
                secondary: AppColors.champagneGold400,
                surface: isDark ? AppColors.darkSurface : AppColors.surface,
                isDark: isDark,
              ),
            );
          },
        ),
        if (widget.showLabel) ...[
          const SizedBox(height: 20),
          AnimatedBuilder(
            animation: _shimmerCtrl,
            builder: (context, child) {
              return ShaderMask(
                shaderCallback: (bounds) {
                  final dx = _shimmerCtrl.value * 3 - 1;
                  return LinearGradient(
                    begin: Alignment(dx - 0.3, 0),
                    end: Alignment(dx + 0.3, 0),
                    colors: [
                      scheme.onSurface.withValues(alpha: 0.5),
                      AppColors.champagneGold400,
                      scheme.onSurface.withValues(alpha: 0.5),
                    ],
                    stops: const [0.0, 0.5, 1.0],
                  ).createShader(bounds);
                },
                child: Text(
                  'Dresser',
                  style: GoogleFonts.playfairDisplay(
                    textStyle: AppTypography.headlineSmall.copyWith(
                      color: Colors.white,
                      letterSpacing: -0.3,
                    ),
                  ),
                ),
              );
            },
          ),
        ],
      ],
    );
  }
}

class _BrandLoadingPainter extends CustomPainter {
  final double spin;
  final double breathe;
  final Color primary;
  final Color secondary;
  final Color surface;
  final bool isDark;

  _BrandLoadingPainter({
    required this.spin,
    required this.breathe,
    required this.primary,
    required this.secondary,
    required this.surface,
    required this.isDark,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final maxR = size.width / 2 - 2;

    // Outer breathing glow
    final glowR = maxR + 4 + breathe * 6;
    canvas.drawCircle(
      center,
      glowR,
      Paint()
        ..color = primary.withValues(alpha: 0.04 + breathe * 0.03)
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 12),
    );

    // 3 orbital rings at different speeds
    for (var i = 0; i < 3; i++) {
      final ringR = maxR * (0.55 + i * 0.2);
      final speed = 1.0 + i * 0.6;
      final angle = spin * math.pi * 2 * speed;
      final alpha = (0.15 - i * 0.04).clamp(0.03, 0.2);
      final strokeW = 1.2 - i * 0.2;

      final arcLen = math.pi * (0.6 + i * 0.3);
      canvas.drawArc(
        Rect.fromCircle(center: center, radius: ringR),
        angle,
        arcLen,
        false,
        Paint()
          ..color = (i == 0 ? primary : (i == 1 ? secondary : primary))
              .withValues(alpha: alpha)
          ..style = PaintingStyle.stroke
          ..strokeWidth = strokeW
          ..strokeCap = StrokeCap.round,
      );
    }

    // Main arc with gradient
    final mainR = maxR - 1;
    final sweepAngle = math.pi * 1.4;
    final startAngle = spin * math.pi * 2 - math.pi / 2;

    // Track
    canvas.drawCircle(
      center,
      mainR,
      Paint()
        ..color = primary.withValues(alpha: isDark ? 0.08 : 0.05)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2.2,
    );

    // Gradient arc
    final gradient = SweepGradient(
      startAngle: startAngle,
      endAngle: startAngle + sweepAngle,
      colors: [
        primary.withValues(alpha: 0),
        primary.withValues(alpha: 0.7),
        secondary,
      ],
      stops: const [0, 0.6, 1],
      transform: GradientRotation(startAngle),
    );

    canvas.drawArc(
      Rect.fromCircle(center: center, radius: mainR),
      startAngle,
      sweepAngle,
      false,
      Paint()
        ..shader = gradient.createShader(
          Rect.fromCircle(center: center, radius: mainR),
        )
        ..style = PaintingStyle.stroke
        ..strokeWidth = 2.2
        ..strokeCap = StrokeCap.round,
    );

    // Leading dot with glow
    final dotAngle = startAngle + sweepAngle;
    final dotPos = Offset(
      center.dx + mainR * math.cos(dotAngle),
      center.dy + mainR * math.sin(dotAngle),
    );
    canvas.drawCircle(
      dotPos,
      5,
      Paint()
        ..color = secondary.withValues(alpha: 0.3)
        ..maskFilter = const MaskFilter.blur(BlurStyle.normal, 6),
    );
    canvas.drawCircle(dotPos, 2.5, Paint()..color = secondary);

    // Center "D" initial
    final textPainter = TextPainter(
      text: TextSpan(
        text: 'D',
        style: TextStyle(
          fontSize: size.width * 0.28,
          fontWeight: FontWeight.w600,
          color: primary.withValues(alpha: 0.25 + breathe * 0.15),
          fontFamily: 'Playfair Display',
        ),
      ),
      textDirection: TextDirection.ltr,
    )..layout();
    textPainter.paint(
      canvas,
      Offset(
        center.dx - textPainter.width / 2,
        center.dy - textPainter.height / 2,
      ),
    );
  }

  @override
  bool shouldRepaint(_BrandLoadingPainter old) =>
      old.spin != spin || old.breathe != breathe;
}
