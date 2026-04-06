import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:iconsax/iconsax.dart';

import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../shared/widgets/app_entrance.dart';

class GenderAgeStep extends StatelessWidget {
  final String gender;
  final int age;
  final ValueChanged<String> onGenderChanged;
  final ValueChanged<int> onAgeChanged;

  const GenderAgeStep({
    super.key,
    required this.gender,
    required this.age,
    required this.onGenderChanged,
    required this.onAgeChanged,
  });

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
              'Пол и возраст',
              style: Theme.of(context).textTheme.headlineMedium,
            ),
          ),
          AppSpacing.vSm,
          AppEntrance(
            delay: const Duration(milliseconds: 110),
            child: Text(
              'Поможет подобрать подходящие образы',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Theme.of(context).colorScheme.onSurface.withValues(alpha: 0.65),
                  ),
            ),
          ),
          AppSpacing.vLg,
          AppEntrance(
            delay: const Duration(milliseconds: 160),
            child: _buildGenderCards(context),
          ),
          AppSpacing.vXl,
          AppEntrance(
            delay: const Duration(milliseconds: 210),
            child: Text(
              'Возраст',
              style: Theme.of(context).textTheme.titleLarge,
            ),
          ),
          AppSpacing.vMd,
          AppEntrance(
            delay: const Duration(milliseconds: 260),
            child: Container(
              padding: AppSpacing.screenAll,
              decoration: BoxDecoration(
                color: Theme.of(context).colorScheme.surface,
                borderRadius:
                    BorderRadius.circular(AppSpacing.borderRadiusMd),
              ),
              child: Column(
                children: [
                  Text(
                    '$age',
                    style: Theme.of(context).textTheme.displaySmall?.copyWith(
                          color: Theme.of(context).colorScheme.tertiary,
                          fontWeight: FontWeight.w700,
                        ),
                  ),
                  SliderTheme(
                    data: SliderTheme.of(context).copyWith(
                      activeTrackColor: Theme.of(context).colorScheme.tertiary,
                      inactiveTrackColor: Theme.of(context).colorScheme.surfaceContainerHighest,
                      thumbColor: Theme.of(context).colorScheme.tertiary,
                      overlayColor:
                          Theme.of(context).colorScheme.tertiary.withValues(alpha: 0.2),
                    ),
                    child: Slider(
                      value: age.toDouble(),
                      min: 14,
                      max: 80,
                      divisions: 66,
                      onChanged: (v) {
                        HapticFeedback.selectionClick();
                        onAgeChanged(v.round());
                      },
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildGenderCards(BuildContext context) {
    final options = [
      ('Мужской', Iconsax.man),
      ('Женский', Iconsax.woman),
    ];

    return Column(
      children: options.map((option) {
        final isSelected = gender == option.$1;
        return Padding(
          padding: const EdgeInsets.only(bottom: AppSpacing.sm),
          child: _GenderCard(
            label: option.$1,
            icon: option.$2,
            isSelected: isSelected,
            onTap: () => onGenderChanged(option.$1),
          ),
        );
      }).toList(),
    );
  }
}

class _GenderCard extends StatelessWidget {
  final String label;
  final IconData icon;
  final bool isSelected;
  final VoidCallback onTap;

  const _GenderCard({
    required this.label,
    required this.icon,
    required this.isSelected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Material(
      color: Colors.transparent,
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
        child: AnimatedContainer(
          duration: AppMotion.fast,
          curve: AppMotion.standard,
          padding: const EdgeInsets.symmetric(
            horizontal: AppSpacing.lg,
            vertical: AppSpacing.lg,
          ),
          decoration: BoxDecoration(
            color: isSelected
                ? Theme.of(context).colorScheme.tertiary.withValues(alpha: 0.14)
                : Theme.of(context).colorScheme.surface,
            borderRadius:
                BorderRadius.circular(AppSpacing.borderRadiusMd),
            border: Border.all(
              color: isSelected
                  ? Theme.of(context).colorScheme.tertiary
                  : Theme.of(context).colorScheme.outline.withValues(alpha: 0.5),
              width: isSelected ? 2 : 1,
            ),
          ),
          child: Row(
            children: [
              Icon(
                icon,
                size: 32,
                color: isSelected
                    ? Theme.of(context).colorScheme.tertiary
                    : Theme.of(context).colorScheme.onSurface.withValues(alpha: 0.55),
              ),
              AppSpacing.hMd,
              Text(
                label,
                style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      color: Theme.of(context).colorScheme.onSurface,
                      fontWeight: isSelected ? FontWeight.w600 : FontWeight.w500,
                    ),
              ),
              const Spacer(),
              if (isSelected)
                Icon(
                  Icons.check_circle_rounded,
                  color: Theme.of(context).colorScheme.tertiary,
                  size: 24,
                ),
            ],
          ),
        ),
      ),
    );
  }
}
