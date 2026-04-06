import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:iconsax/iconsax.dart';

import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../shared/widgets/app_entrance.dart';
import '../../../../shared/widgets/app_tap_scale.dart';

class BodyParamsStep extends StatelessWidget {
  final String gender;
  final double height;
  final double weight;
  final String bodyType;
  final double shoulderScale;
  final double waistScale;
  final double hipScale;
  final double muscleTone;
  final ValueChanged<String> onGenderChanged;
  final ValueChanged<double> onHeightChanged;
  final ValueChanged<double> onWeightChanged;
  final ValueChanged<String> onBodyTypeChanged;
  final ValueChanged<double> onShoulderScaleChanged;
  final ValueChanged<double> onWaistScaleChanged;
  final ValueChanged<double> onHipScaleChanged;
  final ValueChanged<double> onMuscleToneChanged;

  const BodyParamsStep({
    super.key,
    required this.gender,
    required this.height,
    required this.weight,
    required this.bodyType,
    required this.shoulderScale,
    required this.waistScale,
    required this.hipScale,
    required this.muscleTone,
    required this.onGenderChanged,
    required this.onHeightChanged,
    required this.onWeightChanged,
    required this.onBodyTypeChanged,
    required this.onShoulderScaleChanged,
    required this.onWaistScaleChanged,
    required this.onHipScaleChanged,
    required this.onMuscleToneChanged,
  });

  static const List<({String label, IconData icon})> _bodyTypes = [
    (label: 'Песочные часы', icon: Iconsax.magic_star),
    (label: 'Прямоугольник', icon: Icons.crop_7_5),
    (label: 'Треугольник (груша)', icon: Icons.change_history_outlined),
    (label: 'Перевёрнутый треугольник', icon: Iconsax.arrow_up_2),
    (label: 'Овал', icon: Icons.circle_outlined),
    (label: 'Ромб', icon: Icons.diamond_outlined),
    (label: 'Атлетический V', icon: Iconsax.medal_star),
    (label: 'Атлетический H', icon: Iconsax.activity),
    (label: 'Трапеция', icon: Iconsax.triangle),
    (label: 'Эктоморф', icon: Iconsax.arrange_square),
    (label: 'Мезоморф', icon: Iconsax.personalcard),
    (label: 'Эндоморф', icon: Iconsax.profile_2user),
  ];

  @override
  Widget build(BuildContext context) {
    return SingleChildScrollView(
      padding: AppSpacing.screenAll,
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          AppEntrance(
            delay: const Duration(milliseconds: 60),
            child: Text(
              'Параметры тела',
              style: Theme.of(context).textTheme.headlineMedium,
            ),
          ),
          AppSpacing.vSm,
          AppEntrance(
            delay: const Duration(milliseconds: 110),
            child: Text(
              'Для точного подбора размеров',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Theme.of(context)
                        .colorScheme
                        .onSurface
                        .withValues(alpha: 0.65),
                  ),
            ),
          ),
          AppSpacing.vLg,
          AppEntrance(
            delay: const Duration(milliseconds: 160),
            child: _buildGenderSwitch(context),
          ),
          AppSpacing.vLg,
          AppEntrance(
            delay: const Duration(milliseconds: 210),
            child: _buildMannequinCard(context),
          ),
          AppSpacing.vLg,
          AppEntrance(
            delay: const Duration(milliseconds: 260),
            child: _buildSliderSection(
              context,
              'Рост',
              '${height.round()} см',
              height,
              140,
              210,
              onHeightChanged,
            ),
          ),
          AppSpacing.vLg,
          AppEntrance(
            delay: const Duration(milliseconds: 310),
            child: _buildSliderSection(
              context,
              'Вес',
              '${weight.round()} кг',
              weight,
              40,
              150,
              onWeightChanged,
            ),
          ),
          AppSpacing.vLg,
          AppEntrance(
            delay: const Duration(milliseconds: 360),
            child: _buildMorphSlider(
              context,
              label: 'Плечи',
              value: shoulderScale,
              onChanged: onShoulderScaleChanged,
              leftHint: 'Уже',
              rightHint: 'Шире',
            ),
          ),
          AppSpacing.vMd,
          AppEntrance(
            delay: const Duration(milliseconds: 410),
            child: _buildMorphSlider(
              context,
              label: 'Талия',
              value: waistScale,
              onChanged: onWaistScaleChanged,
              leftHint: 'Уже',
              rightHint: 'Свободнее',
            ),
          ),
          AppSpacing.vMd,
          AppEntrance(
            delay: const Duration(milliseconds: 460),
            child: _buildMorphSlider(
              context,
              label: 'Бёдра',
              value: hipScale,
              onChanged: onHipScaleChanged,
              leftHint: 'Уже',
              rightHint: 'Шире',
            ),
          ),
          AppSpacing.vMd,
          AppEntrance(
            delay: const Duration(milliseconds: 510),
            child: _buildMorphSlider(
              context,
              label: 'Мышечный тонус',
              value: muscleTone,
              onChanged: onMuscleToneChanged,
              leftHint: 'Мягче',
              rightHint: 'Выраженнее',
            ),
          ),
          AppSpacing.vXl,
          AppEntrance(
            delay: const Duration(milliseconds: 560),
            child: Text(
              'Тип фигуры',
              style: Theme.of(context).textTheme.titleLarge,
            ),
          ),
          AppSpacing.vMd,
          AppEntrance(
            delay: const Duration(milliseconds: 610),
            child: Wrap(
              spacing: AppSpacing.sm,
              runSpacing: AppSpacing.sm,
              children: _bodyTypes.map((type) {
                final isSelected = bodyType == type.label;
                return _BodyTypeChip(
                  label: type.label,
                  icon: type.icon,
                  isSelected: isSelected,
                  onTap: () {
                    HapticFeedback.selectionClick();
                    onBodyTypeChanged(type.label);
                  },
                );
              }).toList(),
            ),
          ),
          AppSpacing.vSm,
          AppEntrance(
            delay: const Duration(milliseconds: 660),
            child: Text(
              'Манекен обновляется при каждом изменении параметров.',
              style: Theme.of(context).textTheme.bodySmall?.copyWith(
                    color: Theme.of(context)
                        .colorScheme
                        .onSurface
                        .withValues(alpha: 0.65),
                  ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildGenderSwitch(BuildContext context) {
    return Row(
      children: [
        Expanded(
          child: _GenderPill(
            label: 'Мужской',
            icon: Iconsax.man,
            isSelected: gender == 'Мужской',
            onTap: () => onGenderChanged('Мужской'),
          ),
        ),
        AppSpacing.hSm,
        Expanded(
          child: _GenderPill(
            label: 'Женский',
            icon: Iconsax.woman,
            isSelected: gender == 'Женский',
            onTap: () => onGenderChanged('Женский'),
          ),
        ),
      ],
    );
  }

  Widget _buildMannequinCard(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return AnimatedContainer(
      duration: AppMotion.sectionEntrance,
      curve: AppMotion.emphasized,
      padding: const EdgeInsets.all(AppSpacing.lg),
      decoration: BoxDecoration(
        borderRadius: BorderRadius.circular(AppSpacing.borderRadiusLg),
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [
            scheme.surface,
            scheme.surfaceContainerHighest.withValues(alpha: 0.55),
          ],
        ),
        border: Border.all(color: scheme.outline.withValues(alpha: 0.35)),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Text(
                'Персональный манекен',
                style: Theme.of(context).textTheme.titleMedium,
              ),
              const Spacer(),
              Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: AppSpacing.sm,
                  vertical: AppSpacing.xs,
                ),
                decoration: BoxDecoration(
                  borderRadius: BorderRadius.circular(AppSpacing.borderRadiusFull),
                  color: scheme.tertiary.withValues(alpha: 0.14),
                ),
                child: Text(
                  bodyType,
                  style: Theme.of(context).textTheme.labelMedium?.copyWith(
                        color: scheme.tertiary,
                        fontWeight: FontWeight.w600,
                      ),
                ),
              ),
            ],
          ),
          AppSpacing.vMd,
          Center(
            child: SizedBox(
              height: 230,
              width: 170,
              child: _MannequinView(
                gender: gender,
                bodyType: bodyType,
                shoulderScale: shoulderScale,
                waistScale: waistScale,
                hipScale: hipScale,
                muscleTone: muscleTone,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildSliderSection(
    BuildContext context,
    String label,
    String valueText,
    double value,
    double min,
    double max,
    ValueChanged<double> onChanged,
  ) {
    return Container(
      padding: AppSpacing.screenAll,
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.surface,
        borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
        border: Border.all(
          color: Theme.of(context).colorScheme.outline.withValues(alpha: 0.35),
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                label,
                style: Theme.of(context).textTheme.titleMedium,
              ),
              Text(
                valueText,
                style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      color: Theme.of(context).colorScheme.tertiary,
                      fontWeight: FontWeight.w600,
                    ),
              ),
            ],
          ),
          AppSpacing.vSm,
          SliderTheme(
            data: SliderTheme.of(context).copyWith(
              activeTrackColor: Theme.of(context).colorScheme.tertiary,
              inactiveTrackColor:
                  Theme.of(context).colorScheme.surfaceContainerHighest,
              thumbColor: Theme.of(context).colorScheme.tertiary,
              overlayColor: Theme.of(context)
                  .colorScheme
                  .tertiary
                  .withValues(alpha: 0.2),
            ),
            child: Slider(
              value: value,
              min: min,
              max: max,
              divisions: (max - min).round(),
              onChanged: (v) {
                HapticFeedback.selectionClick();
                onChanged(v);
              },
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildMorphSlider(
    BuildContext context, {
    required String label,
    required double value,
    required ValueChanged<double> onChanged,
    required String leftHint,
    required String rightHint,
  }) {
    return Container(
      padding: const EdgeInsets.all(AppSpacing.md),
      decoration: BoxDecoration(
        color: Theme.of(context).colorScheme.surface,
        borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
        border: Border.all(
          color: Theme.of(context).colorScheme.outline.withValues(alpha: 0.3),
        ),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Text(label, style: Theme.of(context).textTheme.titleSmall),
              const Spacer(),
              Text(
                '${(value * 100).round()}%',
                style: Theme.of(context).textTheme.labelMedium?.copyWith(
                      color: Theme.of(context).colorScheme.tertiary,
                    ),
              ),
            ],
          ),
          Slider(
            value: value,
            min: 0,
            max: 1,
            divisions: 20,
            onChanged: (v) {
              HapticFeedback.selectionClick();
              onChanged(v);
            },
          ),
          Row(
            children: [
              Text(leftHint, style: Theme.of(context).textTheme.bodySmall),
              const Spacer(),
              Text(rightHint, style: Theme.of(context).textTheme.bodySmall),
            ],
          ),
        ],
      ),
    );
  }
}

class _BodyTypeChip extends StatelessWidget {
  final String label;
  final IconData icon;
  final bool isSelected;
  final VoidCallback onTap;

  const _BodyTypeChip({
    required this.label,
    required this.icon,
    required this.isSelected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return AppTapScale(
      onTap: onTap,
      child: AnimatedContainer(
        duration: AppMotion.fast,
        curve: AppMotion.standard,
        padding: const EdgeInsets.symmetric(
          horizontal: AppSpacing.md,
          vertical: AppSpacing.sm,
        ),
        decoration: BoxDecoration(
          color: isSelected
              ? scheme.tertiary.withValues(alpha: 0.14)
              : scheme.surface,
          borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
          border: Border.all(
            color: isSelected
                ? scheme.tertiary
                : scheme.outline.withValues(alpha: 0.45),
            width: isSelected ? 1.6 : 1,
          ),
        ),
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(
              icon,
              size: 18,
              color: isSelected
                  ? scheme.tertiary
                  : scheme.onSurface.withValues(alpha: 0.6),
            ),
            AppSpacing.hSm,
            Text(
              label,
              style: Theme.of(context).textTheme.labelMedium?.copyWith(
                    color: scheme.onSurface,
                    fontWeight: isSelected ? FontWeight.w600 : FontWeight.w500,
                  ),
            ),
          ],
        ),
      ),
    );
  }
}

class _GenderPill extends StatelessWidget {
  final String label;
  final IconData icon;
  final bool isSelected;
  final VoidCallback onTap;

  const _GenderPill({
    required this.label,
    required this.icon,
    required this.isSelected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return AppTapScale(
      onTap: onTap,
      child: AnimatedContainer(
        duration: AppMotion.fast,
        curve: AppMotion.standard,
        padding: const EdgeInsets.symmetric(vertical: AppSpacing.md),
        decoration: BoxDecoration(
          color: isSelected
              ? scheme.tertiary.withValues(alpha: 0.14)
              : scheme.surface,
          borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
          border: Border.all(
            color: isSelected
                ? scheme.tertiary
                : scheme.outline.withValues(alpha: 0.45),
          ),
        ),
        child: Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(
              icon,
              size: 18,
              color: isSelected
                  ? scheme.tertiary
                  : scheme.onSurface.withValues(alpha: 0.6),
            ),
            AppSpacing.hSm,
            Text(
              label,
              style: Theme.of(context).textTheme.titleSmall?.copyWith(
                    color: scheme.onSurface,
                    fontWeight: FontWeight.w600,
                  ),
            ),
          ],
        ),
      ),
    );
  }
}

class _MannequinView extends StatelessWidget {
  final String gender;
  final String bodyType;
  final double shoulderScale;
  final double waistScale;
  final double hipScale;
  final double muscleTone;

  const _MannequinView({
    required this.gender,
    required this.bodyType,
    required this.shoulderScale,
    required this.waistScale,
    required this.hipScale,
    required this.muscleTone,
  });

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final profile = _BodyProfiles.byType(bodyType);
    final isMale = gender == 'Мужской';
    final shoulders = _mix(profile.shoulders, shoulderScale, isMale ? 1.22 : 1.08);
    final waist = _mix(profile.waist, waistScale, isMale ? 0.98 : 0.84);
    final hips = _mix(profile.hips, hipScale, isMale ? 1.04 : 1.18);
    final torso = _mix(profile.torsoHeight, muscleTone, isMale ? 1.02 : 0.98);
    final leg = _mix(profile.legHeight, muscleTone, 1.06);

    return TweenAnimationBuilder<double>(
      duration: AppMotion.sectionEntrance,
      curve: AppMotion.emphasized,
      tween: Tween(begin: 0, end: 1),
      builder: (context, t, child) {
        return Transform.scale(
          scale: 0.94 + (0.06 * t),
          child: Opacity(opacity: 0.75 + (0.25 * t), child: child),
        );
      },
      child: CustomPaint(
        painter: _MannequinPainter(
          color: scheme.tertiary,
          detailColor: scheme.onSurface.withValues(alpha: 0.35),
          shoulders: shoulders,
          waist: waist,
          hips: hips,
          torsoHeight: torso,
          legHeight: leg,
        ),
      ),
    );
  }

  double _mix(double base, double slider, double target) {
    final normalized = (slider - 0.5) * 2;
    if (normalized >= 0) {
      return base + (target - base) * normalized;
    }
    final minTarget = (base * 0.75).clamp(0.5, 1.6);
    return base + (base - minTarget) * normalized;
  }
}

class _BodyProfile {
  final double shoulders;
  final double waist;
  final double hips;
  final double torsoHeight;
  final double legHeight;

  const _BodyProfile({
    required this.shoulders,
    required this.waist,
    required this.hips,
    required this.torsoHeight,
    required this.legHeight,
  });
}

abstract class _BodyProfiles {
  static const _default = _BodyProfile(
    shoulders: 1.0,
    waist: 0.74,
    hips: 1.02,
    torsoHeight: 1.0,
    legHeight: 1.0,
  );

  static const Map<String, _BodyProfile> _map = {
    'Песочные часы': _BodyProfile(
      shoulders: 1.05,
      waist: 0.66,
      hips: 1.06,
      torsoHeight: 1.0,
      legHeight: 1.02,
    ),
    'Прямоугольник': _BodyProfile(
      shoulders: 1.0,
      waist: 0.84,
      hips: 1.0,
      torsoHeight: 1.0,
      legHeight: 1.0,
    ),
    'Треугольник (груша)': _BodyProfile(
      shoulders: 0.88,
      waist: 0.74,
      hips: 1.16,
      torsoHeight: 0.98,
      legHeight: 1.05,
    ),
    'Перевёрнутый треугольник': _BodyProfile(
      shoulders: 1.18,
      waist: 0.76,
      hips: 0.9,
      torsoHeight: 1.02,
      legHeight: 1.0,
    ),
    'Овал': _BodyProfile(
      shoulders: 1.02,
      waist: 0.96,
      hips: 1.04,
      torsoHeight: 0.95,
      legHeight: 0.98,
    ),
    'Ромб': _BodyProfile(
      shoulders: 0.95,
      waist: 0.92,
      hips: 0.95,
      torsoHeight: 0.96,
      legHeight: 1.0,
    ),
    'Атлетический V': _BodyProfile(
      shoulders: 1.24,
      waist: 0.78,
      hips: 0.9,
      torsoHeight: 1.04,
      legHeight: 1.0,
    ),
    'Атлетический H': _BodyProfile(
      shoulders: 1.1,
      waist: 0.88,
      hips: 1.0,
      torsoHeight: 1.02,
      legHeight: 1.02,
    ),
    'Трапеция': _BodyProfile(
      shoulders: 1.08,
      waist: 0.82,
      hips: 0.98,
      torsoHeight: 1.0,
      legHeight: 1.0,
    ),
    'Эктоморф': _BodyProfile(
      shoulders: 0.9,
      waist: 0.72,
      hips: 0.9,
      torsoHeight: 1.08,
      legHeight: 1.1,
    ),
    'Мезоморф': _BodyProfile(
      shoulders: 1.12,
      waist: 0.8,
      hips: 1.0,
      torsoHeight: 1.03,
      legHeight: 1.0,
    ),
    'Эндоморф': _BodyProfile(
      shoulders: 1.0,
      waist: 0.95,
      hips: 1.08,
      torsoHeight: 0.96,
      legHeight: 0.96,
    ),
  };

  static _BodyProfile byType(String type) => _map[type] ?? _default;
}

class _MannequinPainter extends CustomPainter {
  final Color color;
  final Color detailColor;
  final double shoulders;
  final double waist;
  final double hips;
  final double torsoHeight;
  final double legHeight;

  const _MannequinPainter({
    required this.color,
    required this.detailColor,
    required this.shoulders,
    required this.waist,
    required this.hips,
    required this.torsoHeight,
    required this.legHeight,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final centerX = size.width / 2;
    final top = 14.0;
    final bodyTop = 46.0;
    final torsoBottom = bodyTop + (95 * torsoHeight);
    final legBottom = torsoBottom + (80 * legHeight);

    final shoulderHalf = 34 * shoulders;
    final waistHalf = 24 * waist;
    final hipHalf = 30 * hips;

    final paint = Paint()
      ..shader = LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: [
          color.withValues(alpha: 0.5),
          color.withValues(alpha: 0.28),
        ],
      ).createShader(Offset.zero & size);

    final line = Paint()
      ..color = detailColor
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1.4;

    final headPaint = Paint()
      ..color = color.withValues(alpha: 0.38)
      ..style = PaintingStyle.fill;

    canvas.drawCircle(Offset(centerX, top + 14), 14, headPaint);

    final path = Path()
      ..moveTo(centerX - shoulderHalf, bodyTop)
      ..quadraticBezierTo(centerX - shoulderHalf * 0.9, bodyTop + 24,
          centerX - waistHalf, bodyTop + 56)
      ..quadraticBezierTo(centerX - hipHalf, torsoBottom - 12,
          centerX - hipHalf, torsoBottom)
      ..lineTo(centerX - hipHalf * 0.6, legBottom)
      ..lineTo(centerX + hipHalf * 0.6, legBottom)
      ..lineTo(centerX + hipHalf, torsoBottom)
      ..quadraticBezierTo(centerX + hipHalf, torsoBottom - 12,
          centerX + waistHalf, bodyTop + 56)
      ..quadraticBezierTo(
          centerX + shoulderHalf * 0.9, bodyTop + 24, centerX + shoulderHalf, bodyTop)
      ..close();

    canvas.drawShadow(path, Colors.black.withValues(alpha: 0.15), 7, false);
    canvas.drawPath(path, paint);
    canvas.drawPath(path, line);

    canvas.drawLine(
      Offset(centerX, bodyTop + 8),
      Offset(centerX, legBottom - 8),
      line..color = detailColor.withValues(alpha: 0.25),
    );
  }

  @override
  bool shouldRepaint(covariant _MannequinPainter oldDelegate) {
    return oldDelegate.color != color ||
        oldDelegate.detailColor != detailColor ||
        oldDelegate.shoulders != shoulders ||
        oldDelegate.waist != waist ||
        oldDelegate.hips != hips ||
        oldDelegate.torsoHeight != torsoHeight ||
        oldDelegate.legHeight != legHeight;
  }
}
