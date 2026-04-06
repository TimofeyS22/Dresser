import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_motion.dart';
import '../../../../shared/widgets/app_entrance.dart';
import '../../../../shared/widgets/app_tap_scale.dart';

class ColorPreferencesStep extends StatelessWidget {
  final List<String> selectedColors;
  final ValueChanged<List<String>> onColorsChanged;

  const ColorPreferencesStep({
    super.key,
    required this.selectedColors,
    required this.onColorsChanged,
  });

  static const List<_ColorOption> _colors = [
    _ColorOption('black', 'Чёрный', Color(0xFF1A1A1A)),
    _ColorOption('white', 'Белый', Color(0xFFF5F5F5)),
    _ColorOption('beige', 'Бежевый', Color(0xFFD4C4A8)),
    _ColorOption('gray', 'Серый', Color(0xFF8E8E8E)),
    _ColorOption('navy', 'Тёмно-синий', Color(0xFF1B2A4A)),
    _ColorOption('blue', 'Голубой', Color(0xFF5B9BD5)),
    _ColorOption('brown', 'Коричневый', Color(0xFF6B4226)),
    _ColorOption('green', 'Зелёный', Color(0xFF4A7C59)),
    _ColorOption('olive', 'Хаки', Color(0xFF6B7B3A)),
    _ColorOption('red', 'Красный', Color(0xFFB83232)),
    _ColorOption('burgundy', 'Бордовый', Color(0xFF6B1D2A)),
    _ColorOption('pink', 'Розовый', Color(0xFFD4829C)),
    _ColorOption('purple', 'Фиолетовый', Color(0xFF6A3B7B)),
    _ColorOption('yellow', 'Жёлтый', Color(0xFFD4B83D)),
    _ColorOption('orange', 'Оранжевый', Color(0xFFD4783D)),
    _ColorOption('terracotta', 'Терракотовый', Color(0xFFC06044)),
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
              'Любимые цвета',
              style: Theme.of(context).textTheme.headlineMedium,
            ),
          ),
          AppSpacing.vSm,
          AppEntrance(
            delay: const Duration(milliseconds: 110),
            child: Text(
              'Выберите 3–6 цветов, которые вам нравятся',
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
            child: GridView.builder(
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                crossAxisCount: 4,
                mainAxisSpacing: AppSpacing.md,
                crossAxisSpacing: AppSpacing.md,
                childAspectRatio: 0.75,
              ),
              itemCount: _colors.length,
              itemBuilder: (context, index) {
                final color = _colors[index];
                final isSelected = selectedColors.contains(color.key);
                return _ColorChip(
                  option: color,
                  isSelected: isSelected,
                  onTap: () {
                    HapticFeedback.selectionClick();
                    onColorsChanged(_toggleColor(color.key));
                  },
                );
              },
            ),
          ),
          AppSpacing.vMd,
          AppEntrance(
            delay: const Duration(milliseconds: 210),
            child: Center(
              child: Text(
                '${selectedColors.length} / 6',
                style: Theme.of(context).textTheme.labelMedium?.copyWith(
                      color: Theme.of(context)
                          .colorScheme
                          .onSurface
                          .withValues(alpha: 0.5),
                    ),
              ),
            ),
          ),
        ],
      ),
    );
  }

  List<String> _toggleColor(String key) {
    if (selectedColors.contains(key)) {
      return selectedColors.where((c) => c != key).toList();
    }
    if (selectedColors.length >= 6) return selectedColors;
    return [...selectedColors, key];
  }
}

class _ColorOption {
  final String key;
  final String label;
  final Color color;

  const _ColorOption(this.key, this.label, this.color);
}

class _ColorChip extends StatelessWidget {
  final _ColorOption option;
  final bool isSelected;
  final VoidCallback onTap;

  const _ColorChip({
    required this.option,
    required this.isSelected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final isLight =
        option.color.computeLuminance() > 0.5;
    return AppTapScale(
      onTap: onTap,
      child: AnimatedContainer(
        duration: AppMotion.fast,
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
          border: Border.all(
            color: isSelected
                ? Theme.of(context).colorScheme.tertiary
                : Theme.of(context)
                    .colorScheme
                    .outline
                    .withValues(alpha: 0.3),
            width: isSelected ? 2.5 : 1,
          ),
        ),
        child: Column(
          children: [
            Expanded(
              flex: 3,
              child: Container(
                decoration: BoxDecoration(
                  color: option.color,
                  borderRadius: const BorderRadius.vertical(
                    top: Radius.circular(AppSpacing.borderRadiusMd - 1),
                  ),
                ),
                child: isSelected
                    ? Center(
                        child: Icon(
                          Icons.check_rounded,
                          color: isLight ? Colors.black87 : Colors.white,
                          size: 24,
                        ),
                      )
                    : null,
              ),
            ),
            Expanded(
              flex: 1,
              child: Center(
                child: Text(
                  option.label,
                  style: Theme.of(context).textTheme.labelSmall?.copyWith(
                        fontWeight:
                            isSelected ? FontWeight.w600 : FontWeight.w400,
                      ),
                  textAlign: TextAlign.center,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
