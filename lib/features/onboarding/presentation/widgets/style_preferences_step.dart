import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../../../core/theme/app_motion.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../shared/widgets/app_entrance.dart';
import '../../../../shared/widgets/app_tap_scale.dart';

class StylePreferencesStep extends StatelessWidget {
  final List<String> selectedStyles;
  final ValueChanged<List<String>> onStylesChanged;

  const StylePreferencesStep({
    super.key,
    required this.selectedStyles,
    required this.onStylesChanged,
  });

  static const List<String> _styles = [
    'Runway',
    'Business',
    'Date Night',
    'Weekend',
    'Casual',
    'Smart-casual',
    'Streetwear',
    'Классика',
    'Минимализм',
    'Спорт',
    'Бохо',
    'Гранж',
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
              'Стилевые предпочтения',
              style: Theme.of(context).textTheme.headlineMedium,
            ),
          ),
          AppSpacing.vSm,
          AppEntrance(
            delay: const Duration(milliseconds: 110),
            child: Text(
              'Выберите 2–4 стиля (можно несколько)',
              style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                    color: Theme.of(context).colorScheme.onSurface.withValues(alpha: 0.65),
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
                crossAxisCount: 2,
                mainAxisSpacing: AppSpacing.sm,
                crossAxisSpacing: AppSpacing.sm,
                childAspectRatio: 0.8,
              ),
              itemCount: _styles.length,
              itemBuilder: (context, index) {
                final style = _styles[index];
                final isSelected = selectedStyles.contains(style);
                return _StyleCard(
                  label: style,
                  isSelected: isSelected,
                  onTap: () {
                    HapticFeedback.selectionClick();
                    onStylesChanged(_toggleStyle(style));
                  },
                );
              },
            ),
          ),
        ],
      ),
    );
  }

  List<String> _toggleStyle(String style) {
    if (selectedStyles.contains(style)) {
      return selectedStyles.where((s) => s != style).toList();
    }
    if (selectedStyles.length >= 4) return selectedStyles;
    return [...selectedStyles, style];
  }
}

class _StyleCard extends StatelessWidget {
  final String label;
  final bool isSelected;
  final VoidCallback onTap;

  const _StyleCard({
    required this.label,
    required this.isSelected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final visual = _styleVisuals[label] ?? _styleVisuals['Casual']!;
    final colorScheme = Theme.of(context).colorScheme;
    return AppTapScale(
      onTap: onTap,
      child: AnimatedContainer(
          duration: AppMotion.fast,
          curve: AppMotion.standard,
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
          child: Stack(
            children: [
              Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Expanded(
                    flex: 3,
                    child: Container(
                      decoration: BoxDecoration(
                        borderRadius: const BorderRadius.vertical(
                          top: Radius.circular(AppSpacing.borderRadiusMd - 1),
                        ),
                        gradient: LinearGradient(
                          begin: Alignment.topLeft,
                          end: Alignment.bottomRight,
                          colors: visual.gradient,
                        ),
                      ),
                      child: Padding(
                        padding: const EdgeInsets.all(AppSpacing.sm),
                        child: Column(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              visual.code,
                              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                                    color: visual.codeColor,
                                    fontWeight: FontWeight.w600,
                                    letterSpacing: 0.8,
                                  ),
                            ),
                            Wrap(
                              spacing: AppSpacing.xs,
                              runSpacing: AppSpacing.xs,
                              children: visual.tags
                                  .map(
                                    (tag) => Container(
                                      padding: const EdgeInsets.symmetric(
                                        horizontal: AppSpacing.xs,
                                        vertical: 2,
                                      ),
                                      decoration: BoxDecoration(
                                        color: Colors.black.withValues(alpha: 0.18),
                                        borderRadius: BorderRadius.circular(
                                          AppSpacing.borderRadiusSm,
                                        ),
                                      ),
                                      child: Text(
                                        tag,
                                        style: Theme.of(context)
                                            .textTheme
                                            .labelSmall
                                            ?.copyWith(
                                              color: Colors.white,
                                              letterSpacing: 0.2,
                                            ),
                                      ),
                                    ),
                                  )
                                  .toList(),
                            ),
                          ],
                        ),
                      ),
                    ),
                  ),
                  Expanded(
                    flex: 1,
                    child: Padding(
                      padding: const EdgeInsets.all(AppSpacing.sm),
                      child: Center(
                        child: Text(
                          label,
                          style: Theme.of(context).textTheme.labelLarge?.copyWith(
                                color: colorScheme.onSurface,
                                fontWeight:
                                    isSelected ? FontWeight.w600 : FontWeight.w500,
                              ),
                          textAlign: TextAlign.center,
                          maxLines: 1,
                          overflow: TextOverflow.ellipsis,
                        ),
                      ),
                    ),
                  ),
                ],
              ),
              if (isSelected)
                Positioned(
                  top: AppSpacing.sm,
                  right: AppSpacing.sm,
                  child: Container(
                    padding: const EdgeInsets.all(4),
                    decoration: BoxDecoration(
                      color: colorScheme.tertiary,
                      shape: BoxShape.circle,
                    ),
                    child: Icon(
                      Icons.check_rounded,
                      size: 16,
                      color: Colors.white,
                    ),
                  ),
                ),
            ],
          ),
        ),
    );
  }
}

class _StyleVisual {
  final String code;
  final List<Color> gradient;
  final Color codeColor;
  final List<String> tags;

  const _StyleVisual({
    required this.code,
    required this.gradient,
    required this.codeColor,
    required this.tags,
  });
}

const Map<String, _StyleVisual> _styleVisuals = {
  'Runway': _StyleVisual(
    code: 'R00',
    gradient: [Color(0xFF5E1E33), Color(0xFFA44A60)],
    codeColor: Color(0xFFF7E7D2),
    tags: ['Editorial', 'Bold'],
  ),
  'Business': _StyleVisual(
    code: 'B01',
    gradient: [Color(0xFF263447), Color(0xFF4B5F7A)],
    codeColor: Color(0xFFEDEFF5),
    tags: ['Tailored', 'Sharp'],
  ),
  'Date Night': _StyleVisual(
    code: 'D02',
    gradient: [Color(0xFF53203A), Color(0xFF8D4C6A)],
    codeColor: Color(0xFFFCE8F1),
    tags: ['Evening', 'Refined'],
  ),
  'Weekend': _StyleVisual(
    code: 'W03',
    gradient: [Color(0xFF49636A), Color(0xFF7E9B9F)],
    codeColor: Color(0xFFEAF4F5),
    tags: ['Relaxed', 'Chic'],
  ),
  'Casual': _StyleVisual(
    code: 'C01',
    gradient: [Color(0xFFD9CCBF), Color(0xFFB89F88)],
    codeColor: Color(0xFF2F241A),
    tags: ['Soft', 'Daily'],
  ),
  'Smart-casual': _StyleVisual(
    code: 'S02',
    gradient: [Color(0xFFCDD7E6), Color(0xFFA9B9CF)],
    codeColor: Color(0xFF1E2B3E),
    tags: ['Tailored', 'Modern'],
  ),
  'Streetwear': _StyleVisual(
    code: 'ST3',
    gradient: [Color(0xFFCBC7D9), Color(0xFF9990B7)],
    codeColor: Color(0xFF211B35),
    tags: ['Urban', 'Edge'],
  ),
  'Классика': _StyleVisual(
    code: 'CL4',
    gradient: [Color(0xFFD5D7DC), Color(0xFFAAAFBA)],
    codeColor: Color(0xFF242833),
    tags: ['Elegant', 'Timeless'],
  ),
  'Минимализм': _StyleVisual(
    code: 'M05',
    gradient: [Color(0xFFE5E5E5), Color(0xFFC9C9C9)],
    codeColor: Color(0xFF202020),
    tags: ['Clean', 'Quiet'],
  ),
  'Спорт': _StyleVisual(
    code: 'SP6',
    gradient: [Color(0xFFCBE3D6), Color(0xFFA6C8B6)],
    codeColor: Color(0xFF1D3A2E),
    tags: ['Dynamic', 'Light'],
  ),
  'Бохо': _StyleVisual(
    code: 'B07',
    gradient: [Color(0xFFE7CFBE), Color(0xFFC7A07F)],
    codeColor: Color(0xFF402312),
    tags: ['Free', 'Layered'],
  ),
  'Гранж': _StyleVisual(
    code: 'G08',
    gradient: [Color(0xFFCFCFD4), Color(0xFFA6A7AF)],
    codeColor: Color(0xFF1F2025),
    tags: ['Raw', 'Contrast'],
  ),
};
