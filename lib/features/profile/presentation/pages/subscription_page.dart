import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:iconsax/iconsax.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../../../core/theme/app_colors.dart';
import '../../../../core/theme/app_spacing.dart';
import '../../../../core/theme/app_typography.dart';
import '../../../../core/services/subscription_service.dart';
import '../../../../shared/widgets/app_entrance.dart';
import '../../../../shared/widgets/app_tap_scale.dart';

class SubscriptionPage extends StatefulWidget {
  const SubscriptionPage({super.key});

  @override
  State<SubscriptionPage> createState() => _SubscriptionPageState();
}

class _SubscriptionPageState extends State<SubscriptionPage> {
  Future<void> _handlePurchase(String plan) async {
    final uri = Uri.parse('https://drssr.ru/premium?plan=$plan');
    if (await canLaunchUrl(uri)) {
      await launchUrl(uri, mode: LaunchMode.externalApplication);
    } else if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Не удалось открыть страницу оплаты')),
      );
    }
  }

  Future<void> _handleRestore() async {
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(
        content: Text('Для восстановления подписки войдите в аккаунт на drssr.ru'),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final cs = Theme.of(context).colorScheme;

    return Scaffold(
      backgroundColor: cs.surface,
      appBar: AppBar(
        backgroundColor: cs.surface,
        surfaceTintColor: Colors.transparent,
        leading: IconButton(
          icon: Icon(Iconsax.arrow_left, color: cs.onSurface),
          onPressed: () => context.pop(),
        ),
        title: Text(
          'Подписка',
          style: AppTypography.titleLarge.copyWith(color: cs.onSurface),
        ),
        centerTitle: true,
      ),
      body: ListView(
        padding: const EdgeInsets.symmetric(horizontal: AppSpacing.screenPadding),
        children: [
          AppSpacing.vMd,
          AppEntrance(
            delay: const Duration(milliseconds: 50),
            child: _CurrentPlanBanner(cs: cs),
          ),
          AppSpacing.vLg,
          AppEntrance(
            delay: const Duration(milliseconds: 120),
            child: _PlanCarousel(cs: cs, onSelectPlan: _handlePurchase),
          ),
          AppSpacing.vLg,
          AppEntrance(
            delay: const Duration(milliseconds: 200),
            child: _TrialButton(cs: cs, onTap: () => _handlePurchase('premium')),
          ),
          AppSpacing.vXl,
          AppEntrance(
            delay: const Duration(milliseconds: 280),
            child: _FeatureTable(cs: cs),
          ),
          AppSpacing.vLg,
          Center(
            child: TextButton(
              onPressed: _handleRestore,
              child: Text(
                'Восстановить покупку',
                style: AppTypography.bodySmall.copyWith(
                  color: cs.onSurface.withValues(alpha: 0.5),
                ),
              ),
            ),
          ),
          AppSpacing.vSm,
          _LegalLinks(cs: cs),
          AppSpacing.vXxl,
        ],
      ),
    );
  }
}

class _CurrentPlanBanner extends StatelessWidget {
  final ColorScheme cs;
  const _CurrentPlanBanner({required this.cs});

  @override
  Widget build(BuildContext context) {
    final plan = SubscriptionService.currentPlan;
    final isPaid = plan != SubscriptionPlan.free;

    return Container(
      padding: const EdgeInsets.all(AppSpacing.md),
      decoration: BoxDecoration(
        gradient: isPaid
            ? const LinearGradient(colors: [AppColors.burgundy600, Color(0xFF4A1224)])
            : null,
        color: isPaid ? null : cs.surfaceContainerHighest,
        borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
      ),
      child: Row(
        children: [
          Container(
            width: 40,
            height: 40,
            decoration: BoxDecoration(
              color: isPaid
                  ? Colors.white.withValues(alpha: 0.15)
                  : AppColors.champagneGold400.withValues(alpha: 0.12),
              borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
            ),
            child: Icon(
              isPaid ? Iconsax.crown_15 : Iconsax.crown,
              color: isPaid ? Colors.white : AppColors.champagneGold400,
              size: 20,
            ),
          ),
          const SizedBox(width: AppSpacing.md),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Текущий план: ${SubscriptionService.planDisplayName}',
                  style: AppTypography.titleSmall.copyWith(
                    color: isPaid ? Colors.white : cs.onSurface,
                  ),
                ),
                const SizedBox(height: 2),
                Text(
                  SubscriptionService.planPrice,
                  style: AppTypography.bodySmall.copyWith(
                    color: isPaid
                        ? Colors.white.withValues(alpha: 0.7)
                        : cs.onSurface.withValues(alpha: 0.5),
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

class _PlanCarousel extends StatelessWidget {
  final ColorScheme cs;
  final ValueChanged<String>? onSelectPlan;
  const _PlanCarousel({required this.cs, this.onSelectPlan});

  @override
  Widget build(BuildContext context) {
    return SizedBox(
      height: 320,
      child: ListView(
        scrollDirection: Axis.horizontal,
        clipBehavior: Clip.none,
        children: [
          _PlanCard(
            cs: cs,
            name: 'Базовый',
            price: 'Бесплатно',
            period: '',
            features: const [
              '5 образов в день',
              '10 свайпов в день',
              'Гардероб: 20 вещей',
              'Базовая погода',
            ],
            isCurrent: SubscriptionService.currentPlan == SubscriptionPlan.free,
            gradient: null,
          ),
          const SizedBox(width: 12),
          _PlanCard(
            cs: cs,
            name: 'Premium',
            price: '449 ₽',
            period: '/ месяц',
            badge: 'Популярный',
            features: const [
              'Безлимит образов и свайпов',
              'AI-стилист (15 сообщ/день)',
              'Гардероб: 200 вещей',
              'Капсулы (до 5)',
              'Style DNA анализ',
              'Погода + рекомендации',
              'Без рекламы',
            ],
            isCurrent: SubscriptionService.currentPlan == SubscriptionPlan.premium,
            gradient: const LinearGradient(
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
              colors: [AppColors.burgundy600, Color(0xFF4A1224)],
            ),
            onSelect: () => onSelectPlan?.call('premium'),
          ),
          const SizedBox(width: 12),
          _PlanCard(
            cs: cs,
            name: 'Pro',
            price: '899 ₽',
            period: '/ месяц',
            badge: 'Максимум',
            features: const [
              'Всё из Premium',
              'Безлимитный AI-стилист',
              'Безлимит гардероб и капсулы',
              'Виртуальная примерка',
              'Приоритетная поддержка',
              'Ранний доступ',
            ],
            isCurrent: SubscriptionService.currentPlan == SubscriptionPlan.pro,
            gradient: const LinearGradient(
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
              colors: [AppColors.champagneGold400, Color(0xFFB8956A)],
            ),
            onSelect: () => onSelectPlan?.call('pro'),
          ),
          const SizedBox(width: 4),
        ],
      ),
    );
  }
}

class _PlanCard extends StatelessWidget {
  final ColorScheme cs;
  final String name;
  final String price;
  final String period;
  final String? badge;
  final List<String> features;
  final bool isCurrent;
  final LinearGradient? gradient;
  final VoidCallback? onSelect;

  const _PlanCard({
    required this.cs,
    required this.name,
    required this.price,
    required this.period,
    this.badge,
    required this.features,
    required this.isCurrent,
    this.gradient,
    this.onSelect,
  });

  bool get _isDark => gradient != null;

  @override
  Widget build(BuildContext context) {
    return AppTapScale(
      onTap: isCurrent ? null : onSelect,
      child: Container(
        width: 220,
        padding: const EdgeInsets.all(AppSpacing.md),
        decoration: BoxDecoration(
          gradient: gradient,
          color: gradient == null ? cs.surfaceContainerHighest : null,
          borderRadius: BorderRadius.circular(AppSpacing.borderRadiusLg),
          border: isCurrent
              ? Border.all(color: AppColors.burgundy600, width: 2)
              : null,
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (badge != null)
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                margin: const EdgeInsets.only(bottom: 8),
                decoration: BoxDecoration(
                  color: _isDark
                      ? Colors.white.withValues(alpha: 0.2)
                      : AppColors.burgundy600.withValues(alpha: 0.1),
                  borderRadius: BorderRadius.circular(6),
                ),
                child: Text(
                  badge!,
                  style: AppTypography.labelSmall.copyWith(
                    color: _isDark ? Colors.white : AppColors.burgundy600,
                    fontWeight: FontWeight.w700,
                    fontSize: 10,
                  ),
                ),
              ),
            Text(
              name,
              style: AppTypography.titleMedium.copyWith(
                color: _isDark ? Colors.white : cs.onSurface,
                fontWeight: FontWeight.w700,
              ),
            ),
            const SizedBox(height: 4),
            Row(
              crossAxisAlignment: CrossAxisAlignment.baseline,
              textBaseline: TextBaseline.alphabetic,
              children: [
                Text(
                  price,
                  style: AppTypography.headlineMedium.copyWith(
                    color: _isDark ? Colors.white : cs.onSurface,
                    fontWeight: FontWeight.w800,
                  ),
                ),
                if (period.isNotEmpty)
                  Text(
                    period,
                    style: AppTypography.bodySmall.copyWith(
                      color: _isDark
                          ? Colors.white.withValues(alpha: 0.6)
                          : cs.onSurface.withValues(alpha: 0.5),
                    ),
                  ),
              ],
            ),
            const SizedBox(height: 12),
            const Divider(height: 1),
            const SizedBox(height: 12),
            ...features.map((f) => Padding(
              padding: const EdgeInsets.only(bottom: 6),
              child: Row(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Icon(
                    Iconsax.tick_circle,
                    size: 14,
                    color: _isDark
                        ? Colors.white.withValues(alpha: 0.8)
                        : AppColors.sage500,
                  ),
                  const SizedBox(width: 6),
                  Expanded(
                    child: Text(
                      f,
                      style: AppTypography.bodySmall.copyWith(
                        color: _isDark
                            ? Colors.white.withValues(alpha: 0.85)
                            : cs.onSurface.withValues(alpha: 0.75),
                        fontSize: 12,
                        height: 1.3,
                      ),
                    ),
                  ),
                ],
              ),
            )),
            const Spacer(),
            if (isCurrent)
              Container(
                width: double.infinity,
                padding: const EdgeInsets.symmetric(vertical: 10),
                decoration: BoxDecoration(
                  color: _isDark
                      ? Colors.white.withValues(alpha: 0.15)
                      : cs.onSurface.withValues(alpha: 0.08),
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Center(
                  child: Text(
                    'Текущий план',
                    style: AppTypography.labelMedium.copyWith(
                      color: _isDark ? Colors.white : cs.onSurface,
                    ),
                  ),
                ),
              )
            else
              Container(
                width: double.infinity,
                padding: const EdgeInsets.symmetric(vertical: 10),
                decoration: BoxDecoration(
                  color: _isDark
                      ? Colors.white
                      : AppColors.burgundy600,
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Center(
                  child: Text(
                    'Выбрать',
                    style: AppTypography.labelMedium.copyWith(
                      color: _isDark ? AppColors.burgundy600 : Colors.white,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                ),
              ),
          ],
        ),
      ),
    );
  }
}

class _TrialButton extends StatelessWidget {
  final ColorScheme cs;
  final VoidCallback? onTap;
  const _TrialButton({required this.cs, this.onTap});

  @override
  Widget build(BuildContext context) {
    if (SubscriptionService.isPremiumOrHigher) return const SizedBox.shrink();

    return AppTapScale(
      onTap: onTap,
      child: Container(
        width: double.infinity,
        height: 56,
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
          gradient: AppColors.burgundyToGold,
          boxShadow: [
            BoxShadow(
              color: AppColors.burgundy600.withValues(alpha: 0.3),
              blurRadius: 16,
              offset: const Offset(0, 6),
            ),
          ],
        ),
        child: Center(
          child: Text(
            '7 дней Premium бесплатно',
            style: AppTypography.labelLarge.copyWith(
              color: Colors.white,
              fontWeight: FontWeight.w700,
            ),
          ),
        ),
      ),
    );
  }
}

class _FeatureTable extends StatelessWidget {
  final ColorScheme cs;
  const _FeatureTable({required this.cs});

  static const _rows = [
    ('Образы в день', '5', '∞', '∞'),
    ('Свайпы в день', '10', '∞', '∞'),
    ('AI-стилист', '—', '15/день', '∞'),
    ('Гардероб', '20', '200', '∞'),
    ('Капсулы', '—', '5', '∞'),
    ('Style DNA', '—', '✓', '✓'),
    ('Виртуальная примерка', '—', '—', '✓'),
    ('Погода + рекомендации', '—', '✓', '✓'),
    ('Без рекламы', '—', '✓', '✓'),
    ('Приоритетная поддержка', '—', '—', '✓'),
  ];

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(
          'Сравнение планов',
          style: AppTypography.titleMedium.copyWith(color: cs.onSurface),
        ),
        AppSpacing.vMd,
        Container(
          decoration: BoxDecoration(
            border: Border.all(color: cs.outline.withValues(alpha: 0.2)),
            borderRadius: BorderRadius.circular(AppSpacing.borderRadiusMd),
          ),
          child: Column(
            children: [
              _header(),
              ..._rows.map((r) => _row(r.$1, r.$2, r.$3, r.$4)),
            ],
          ),
        ),
      ],
    );
  }

  Widget _header() {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      decoration: BoxDecoration(
        color: cs.surfaceContainerHighest,
        borderRadius: const BorderRadius.vertical(
          top: Radius.circular(AppSpacing.borderRadiusMd - 1),
        ),
      ),
      child: Row(
        children: [
          Expanded(flex: 3, child: Text('Функция', style: _hStyle())),
          Expanded(child: Text('Free', style: _hStyle(), textAlign: TextAlign.center)),
          Expanded(child: Text('Premium', style: _hStyle(color: AppColors.burgundy600), textAlign: TextAlign.center)),
          Expanded(child: Text('Pro', style: _hStyle(color: AppColors.champagneGold400), textAlign: TextAlign.center)),
        ],
      ),
    );
  }

  Widget _row(String feature, String free, String prem, String pro) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      decoration: BoxDecoration(
        border: Border(top: BorderSide(color: cs.outline.withValues(alpha: 0.1))),
      ),
      child: Row(
        children: [
          Expanded(flex: 3, child: Text(feature, style: _cStyle())),
          Expanded(child: Text(free, style: _cStyle(dim: free == '—'), textAlign: TextAlign.center)),
          Expanded(child: Text(prem, style: _cStyle(accent: true), textAlign: TextAlign.center)),
          Expanded(child: Text(pro, style: _cStyle(gold: true), textAlign: TextAlign.center)),
        ],
      ),
    );
  }

  TextStyle _hStyle({Color? color}) => AppTypography.labelSmall.copyWith(
    color: color ?? cs.onSurface.withValues(alpha: 0.5),
    fontWeight: FontWeight.w600,
  );

  TextStyle _cStyle({bool dim = false, bool accent = false, bool gold = false}) {
    Color c = cs.onSurface.withValues(alpha: 0.75);
    if (dim) c = cs.onSurface.withValues(alpha: 0.25);
    if (accent) c = AppColors.burgundy600;
    if (gold) c = AppColors.champagneGold400;
    return AppTypography.bodySmall.copyWith(color: c, fontSize: 12);
  }
}

class _LegalLinks extends StatelessWidget {
  final ColorScheme cs;
  const _LegalLinks({required this.cs});

  @override
  Widget build(BuildContext context) {
    final style = AppTypography.labelSmall.copyWith(
      color: cs.onSurface.withValues(alpha: 0.3),
    );
    return Wrap(
      alignment: WrapAlignment.center,
      crossAxisAlignment: WrapCrossAlignment.center,
      children: [
        TextButton(
          onPressed: () => launchUrl(Uri.parse('https://drssr.ru/terms')),
          style: TextButton.styleFrom(padding: const EdgeInsets.symmetric(horizontal: 6)),
          child: Text('Условия использования', style: style),
        ),
        Container(width: 1, height: 12, color: cs.outline.withValues(alpha: 0.15)),
        TextButton(
          onPressed: () => launchUrl(Uri.parse('https://drssr.ru/privacy')),
          style: TextButton.styleFrom(padding: const EdgeInsets.symmetric(horizontal: 6)),
          child: Text('Политика конфиденциальности', style: style),
        ),
      ],
    );
  }
}
