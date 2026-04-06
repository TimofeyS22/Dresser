import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';

class WelcomeStep extends StatefulWidget {
  const WelcomeStep({super.key});

  @override
  State<WelcomeStep> createState() => _WelcomeStepState();
}

class _WelcomeStepState extends State<WelcomeStep>
    with TickerProviderStateMixin {
  late final AnimationController _enterCtrl;
  late final AnimationController _breatheCtrl;
  late final AnimationController _shimmerCtrl;

  late final Animation<double> _titleFade;
  late final Animation<Offset> _titleSlide;
  late final Animation<double> _subtitleFade;
  late final Animation<double> _visualFade;
  late final Animation<double> _visualScale;
  late final Animation<double> _taglineFade;
  late final Animation<Offset> _taglineSlide;
  late final Animation<double> _pillarsFade;

  @override
  void initState() {
    super.initState();

    _enterCtrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 2200),
    );
    _breatheCtrl = AnimationController(
      vsync: this,
      duration: const Duration(seconds: 6),
    )..repeat(reverse: true);
    _shimmerCtrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 3000),
    )..repeat();

    _titleFade = CurvedAnimation(
      parent: _enterCtrl,
      curve: const Interval(0.0, 0.25, curve: Curves.easeOut),
    );
    _titleSlide = Tween<Offset>(
      begin: const Offset(0, 0.2),
      end: Offset.zero,
    ).animate(CurvedAnimation(
      parent: _enterCtrl,
      curve: const Interval(0.0, 0.3, curve: AppMotion.springGentle),
    ));

    _subtitleFade = CurvedAnimation(
      parent: _enterCtrl,
      curve: const Interval(0.12, 0.35, curve: Curves.easeOut),
    );

    _visualFade = CurvedAnimation(
      parent: _enterCtrl,
      curve: const Interval(0.2, 0.55, curve: Curves.easeOut),
    );
    _visualScale = Tween<double>(begin: 0.85, end: 1.0).animate(
      CurvedAnimation(
        parent: _enterCtrl,
        curve: const Interval(0.2, 0.6, curve: AppMotion.springDramatic),
      ),
    );

    _pillarsFade = CurvedAnimation(
      parent: _enterCtrl,
      curve: const Interval(0.35, 0.65, curve: Curves.easeOut),
    );

    _taglineFade = CurvedAnimation(
      parent: _enterCtrl,
      curve: const Interval(0.55, 0.8, curve: Curves.easeOut),
    );
    _taglineSlide = Tween<Offset>(
      begin: const Offset(0, 0.15),
      end: Offset.zero,
    ).animate(CurvedAnimation(
      parent: _enterCtrl,
      curve: const Interval(0.55, 0.85, curve: AppMotion.springGentle),
    ));

    _enterCtrl.forward();
  }

  @override
  void dispose() {
    _enterCtrl.dispose();
    _breatheCtrl.dispose();
    _shimmerCtrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final isDark = Theme.of(context).brightness == Brightness.dark;

    return LayoutBuilder(
      builder: (context, constraints) {
        return SingleChildScrollView(
          padding: const EdgeInsets.symmetric(horizontal: 32),
          child: ConstrainedBox(
            constraints: BoxConstraints(minHeight: constraints.maxHeight),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                const SizedBox(height: 32),

                // Brand name with shimmer highlight
                SlideTransition(
                  position: _titleSlide,
                  child: FadeTransition(
                    opacity: _titleFade,
                    child: AnimatedBuilder(
                      animation: _shimmerCtrl,
                      builder: (context, child) {
                        return ShaderMask(
                          shaderCallback: (bounds) {
                            final t = _shimmerCtrl.value;
                            return LinearGradient(
                              begin: Alignment(-1.0 + 3.0 * t, 0),
                              end: Alignment(-0.5 + 3.0 * t, 0),
                              colors: [
                                scheme.onSurface,
                                AppColors.champagneGold400,
                                scheme.onSurface,
                              ],
                              stops: const [0.0, 0.5, 1.0],
                            ).createShader(bounds);
                          },
                          blendMode: BlendMode.srcIn,
                          child: child!,
                        );
                      },
                      child: Text(
                        'Dresser',
                        style: GoogleFonts.playfairDisplay(
                          fontSize: 56,
                          fontWeight: FontWeight.w700,
                          letterSpacing: -2,
                          color: scheme.surface,
                        ),
                        textAlign: TextAlign.center,
                      ),
                    ),
                  ),
                ),
                const SizedBox(height: 8),
                FadeTransition(
                  opacity: _subtitleFade,
                  child: Text(
                    'YOUR PERSONAL AI STYLIST',
                    style: AppTypography.labelSmall.copyWith(
                      color: scheme.onSurface.withValues(alpha: 0.55),
                      letterSpacing: 3,
                    ),
                    textAlign: TextAlign.center,
                  ),
                ),

                const SizedBox(height: 40),

                // Visual centerpiece — three fashion pillars
                FadeTransition(
                  opacity: _visualFade,
                  child: ScaleTransition(
                    scale: _visualScale,
                    child: SizedBox(
                      height: 260,
                      child: Stack(
                        alignment: Alignment.center,
                        children: [
                          // Background glow
                          AnimatedBuilder(
                            animation: _breatheCtrl,
                            builder: (_, __) {
                              return Container(
                                width: 200 + _breatheCtrl.value * 20,
                                height: 200 + _breatheCtrl.value * 20,
                                decoration: BoxDecoration(
                                  shape: BoxShape.circle,
                                  gradient: RadialGradient(
                                    colors: [
                                      (isDark ? AppColors.champagneGold400 : scheme.tertiary)
                                          .withValues(alpha: 0.08 + _breatheCtrl.value * 0.04),
                                      Colors.transparent,
                                    ],
                                  ),
                                ),
                              );
                            },
                          ),

                          // Concentric rings
                          FadeTransition(
                            opacity: _pillarsFade,
                            child: AnimatedBuilder(
                              animation: _breatheCtrl,
                              builder: (_, __) => CustomPaint(
                                size: const Size(280, 280),
                                painter: _OrbitalRingsPainter(
                                  progress: _breatheCtrl.value,
                                  primary: scheme.tertiary,
                                  secondary: AppColors.champagneGold400,
                                  tertiary: AppColors.weatherSky,
                                ),
                              ),
                            ),
                          ),

                          // Central brand mark
                          Container(
                            width: 88,
                            height: 88,
                            decoration: BoxDecoration(
                              gradient: LinearGradient(
                                begin: Alignment.topLeft,
                                end: Alignment.bottomRight,
                                colors: [scheme.onSurface, scheme.onSurface.withValues(alpha: 0.8)],
                              ),
                              borderRadius: BorderRadius.circular(28),
                              boxShadow: [
                                BoxShadow(
                                  color: scheme.onSurface.withValues(alpha: 0.2),
                                  blurRadius: 40,
                                  spreadRadius: -8,
                                ),
                              ],
                            ),
                            child: Center(
                              child: Text(
                                'D',
                                style: GoogleFonts.playfairDisplay(
                                  fontSize: 40,
                                  fontWeight: FontWeight.w700,
                                  color: scheme.surface,
                                ),
                              ),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                ),

                const SizedBox(height: 40),

                // Three value pillars
                FadeTransition(
                  opacity: _pillarsFade,
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      _ValuePill(label: 'AI-стиль', color: scheme.tertiary),
                      _dot(scheme),
                      _ValuePill(label: 'Погода', color: AppColors.weatherSky),
                      _dot(scheme),
                      _ValuePill(label: 'Персонализация', color: AppColors.champagneGold400),
                    ],
                  ),
                ),

                const SizedBox(height: 32),

                // Tagline
                SlideTransition(
                  position: _taglineSlide,
                  child: FadeTransition(
                    opacity: _taglineFade,
                    child: Column(
                      children: [
                        Text(
                          'Подберём идеальный образ\nна каждый день',
                          style: AppTypography.headlineSmall.copyWith(
                            color: scheme.onSurface,
                            height: 1.4,
                            fontWeight: FontWeight.w500,
                          ),
                          textAlign: TextAlign.center,
                        ),
                      ],
                    ),
                  ),
                ),

                const SizedBox(height: 32),
              ],
            ),
          ),
        );
      },
    );
  }

  Widget _dot(ColorScheme scheme) {
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 10),
      child: Container(
        width: 3,
        height: 3,
        decoration: BoxDecoration(
          color: scheme.onSurface.withValues(alpha: 0.2),
          shape: BoxShape.circle,
        ),
      ),
    );
  }
}

class _ValuePill extends StatelessWidget {
  final String label;
  final Color color;

  const _ValuePill({required this.label, required this.color});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.1),
        borderRadius: BorderRadius.circular(AppSpacing.borderRadiusFull),
      ),
      child: Text(
        label,
        style: AppTypography.labelSmall.copyWith(
          color: color,
          fontWeight: FontWeight.w600,
          letterSpacing: 0,
        ),
      ),
    );
  }
}

class _OrbitalRingsPainter extends CustomPainter {
  final double progress;
  final Color primary;
  final Color secondary;
  final Color tertiary;

  _OrbitalRingsPainter({
    required this.progress,
    required this.primary,
    required this.secondary,
    required this.tertiary,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height / 2);
    final colors = [primary, secondary, tertiary];

    for (var i = 0; i < 5; i++) {
      final baseRadius = 58.0 + i * 22;
      final breathe = math.sin(progress * math.pi + i * 0.7) * 5;
      final radius = baseRadius + breathe;
      final alpha = (0.15 - i * 0.025).clamp(0.02, 0.18);
      final color = colors[i % colors.length];

      final dashCount = 24 + i * 4;
      final sweepAngle = math.pi * 2 / dashCount;
      final rotation = progress * math.pi * (i.isEven ? 0.3 : -0.3);

      final paint = Paint()
        ..color = color.withValues(alpha: alpha)
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1.0
        ..strokeCap = StrokeCap.round;

      for (var d = 0; d < dashCount; d++) {
        if (d % 3 == 0) continue;
        final startA = rotation + d * sweepAngle;
        canvas.drawArc(
          Rect.fromCircle(center: center, radius: radius),
          startA,
          sweepAngle * 0.6,
          false,
          paint,
        );
      }
    }

    // Floating accent dots
    for (var i = 0; i < 3; i++) {
      final angle = progress * math.pi * 2 * 0.15 + i * (math.pi * 2 / 3);
      final r = 75.0 + math.sin(progress * math.pi + i) * 8;
      final pos = Offset(
        center.dx + r * math.cos(angle),
        center.dy + r * math.sin(angle),
      );
      canvas.drawCircle(
        pos,
        2.5,
        Paint()..color = colors[i].withValues(alpha: 0.4),
      );
    }
  }

  @override
  bool shouldRepaint(_OrbitalRingsPainter old) => old.progress != progress;
}
