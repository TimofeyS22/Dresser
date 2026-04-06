import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:iconsax/iconsax.dart';

import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../shared/widgets/app_entrance.dart';
import '../../../../shared/widgets/app_tap_scale.dart';

class BudgetStep extends StatelessWidget {
  final String selectedBudget;
  final ValueChanged<String> onBudgetChanged;

  const BudgetStep({
    super.key,
    required this.selectedBudget,
    required this.onBudgetChanged,
  });

  static const List<({String label, String desc, IconData icon})> _budgets = [
    (
      label: 'Эконом',
      desc: 'до 3000₽',
      icon: Iconsax.wallet_3,
    ),
    (
      label: 'Средний',
      desc: '3000–10000₽',
      icon: Iconsax.wallet_2,
    ),
    (
      label: 'Премиум',
      desc: '10000₽+',
      icon: Iconsax.crown_1,
    ),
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
              'Бюджет на образ',
              style: Theme.of(context).textTheme.headlineMedium,
            ),
          ),
          AppSpacing.vSm,
          AppEntrance(
            delay: const Duration(milliseconds: 110),
            child: Text(
              'Выберите комфортный диапазон цен',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Theme.of(context).colorScheme.onSurface.withValues(alpha: 0.65),
                  ),
            ),
          ),
          AppSpacing.vLg,
          ..._budgets.asMap().entries.map((entry) {
            final budget = entry.value;
            final isSelected = selectedBudget == budget.label;
            return AppEntrance(
              delay: Duration(milliseconds: 160 + entry.key * 50),
              child: Padding(
                padding: const EdgeInsets.only(bottom: AppSpacing.sm),
                child: _BudgetCard(
                  label: budget.label,
                  description: budget.desc,
                  icon: budget.icon,
                  isSelected: isSelected,
                  onTap: () {
                    HapticFeedback.selectionClick();
                    onBudgetChanged(budget.label);
                  },
                ),
              ),
            );
          }),
        ],
      ),
    );
  }
}

class _BudgetCard extends StatelessWidget {
  final String label;
  final String description;
  final IconData icon;
  final bool isSelected;
  final VoidCallback onTap;

  const _BudgetCard({
    required this.label,
    required this.description,
    required this.icon,
    required this.isSelected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return AppTapScale(
      onTap: onTap,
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
              Container(
                padding: const EdgeInsets.all(AppSpacing.md),
                decoration: BoxDecoration(
                  color: isSelected
                      ? Theme.of(context).colorScheme.tertiary.withValues(alpha: 0.2)
                      : Theme.of(context).colorScheme.surfaceContainerHighest,
                  borderRadius:
                      BorderRadius.circular(AppSpacing.borderRadiusSm),
                ),
                child: Icon(
                  icon,
                  size: 28,
                  color: isSelected
                      ? Theme.of(context).colorScheme.tertiary
                      : Theme.of(context).colorScheme.onSurface.withValues(alpha: 0.55),
                ),
              ),
              AppSpacing.hMd,
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      label,
                      style: Theme.of(context).textTheme.titleLarge?.copyWith(
                            color: isSelected
                                ? Theme.of(context).colorScheme.onSurface
                                : Theme.of(context).colorScheme.onSurface,
                            fontWeight:
                                isSelected ? FontWeight.w600 : FontWeight.w500,
                          ),
                    ),
                    AppSpacing.vXs,
                    Text(
                      description,
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                  ],
                ),
              ),
              if (isSelected)
                Icon(
                  Icons.check_circle_rounded,
                  color: Theme.of(context).colorScheme.tertiary,
                  size: 24,
                ),
            ],
          ),
        ),
    );
  }
}
